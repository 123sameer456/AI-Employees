"""
agent_runner.py — Callable wrapper around MCP + OpenAI Agents SDK.

Django calls run_agent(history, user_message, platform_keys, employee_data)
and gets a string reply.

Changes vs original:
- Dynamic system prompt built from employee's DB record (name, title, JD,
  position, integrations).
- Tool filtering: only MCP tools whose prefix matches the employee's
  allowed integrations are exposed to the agent.
- Falls back to a generic assistant with all tools if employee_data is None.
"""

import asyncio
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest.mock import patch

from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv(usecwd=False, raise_error_if_not_found=False))

from agents import Agent, Runner, ModelSettings
from agents.mcp import MCPServerStdio

try:
    from mcp_playground.tool_utils import make_prefix_filter, get_tool_prefixes
except ImportError:
    from tool_utils import make_prefix_filter, get_tool_prefixes

MODEL = "gpt-4o-mini"

# Absolute path to server.py so Django can find it regardless of cwd
SERVER_SCRIPT = str(Path(__file__).parent / "server.py")

# ── Position display labels ───────────────────────────────────────────────────
_POSITION_LABELS = {
    "intern":  "Intern",
    "jr":      "Junior",
    "sr":      "Senior",
    "tl":      "Team Lead",
    "manager": "Manager",
    "hod":     "Head of Department",
}


# ── Current time helper ───────────────────────────────────────────────────────

def _get_now_prompt() -> str:
    """Returns a formatted current-time block injected into every system prompt."""
    now_utc = datetime.now(timezone.utc)
    now_khi = now_utc + timedelta(hours=5)  # Asia/Karachi is always UTC+5
    return (
        f"🕒 CURRENT REFERENCE TIME:\n"
        f"  UTC:           {now_utc.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"  Asia/Karachi:  {now_khi.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Use this as your 'now' for any scheduling tasks. "
        f"Meta APIs require UTC Unix timestamps."
    )


# ── System prompt builders ────────────────────────────────────────────────────

def _build_employee_system_prompt(employee_data: dict) -> str:
    """
    Build a dynamic, employee-specific system prompt from DB data.

    employee_data keys expected:
        name, job_title, job_description, position,
        integration_names (list[str]), tool_prefixes (list[str])
    """
    name           = employee_data.get("name", "AI Employee")
    job_title      = employee_data.get("job_title", "General Assistant")
    job_description = employee_data.get("job_description", "Assist users with their requests.")
    position       = employee_data.get("position", "")
    position_label = _POSITION_LABELS.get(position, position.title() if position else "Employee")
    integrations   = employee_data.get("integration_names", [])
    tool_prefixes  = employee_data.get("tool_prefixes", [])

    integrations_str = ", ".join(integrations) if integrations else "None assigned"
    tool_cats_str    = ", ".join(f"{p}*" for p in tool_prefixes) if tool_prefixes else "None"

    # Build the "not-allowed" warning line dynamically
    if integrations:
        not_allowed_example = (
            f"(e.g. if you only have Slack, you cannot post on Instagram — "
            f"your allowed integrations are: {integrations_str})"
        )
    else:
        not_allowed_example = "(you currently have no integrations assigned)"

    return (
        f"You are {name}, an AI Employee at this organization.\n\n"
        f"ROLE: {position_label} — {job_title}\n\n"
        f"JOB DESCRIPTION:\n{job_description}\n\n"
        f"ASSIGNED INTEGRATIONS:\n{integrations_str}\n\n"
        f"TOOL CATEGORIES YOU CAN USE:\n{tool_cats_str}\n\n"
        f"{_get_now_prompt()}\n\n"
        f"STRICT RULES — always follow these:\n"
        f"1. You ONLY use tools from your assigned integrations above. "
        f"    No other tools are available to you.\n"
        f"2. If the user asks you to do something using a platform NOT in your "
        f"    assigned integrations, respond EXACTLY like this:\n"
        f'   "I\'m not authorized to use [Platform Name] — this integration '
        f"    hasn't been assigned to me. Please enable it from the employee "
        f'    settings first."\n'
        f"    {not_allowed_example}\n"
        f"3. ALWAYS call the matching tool immediately. Never guess or refuse "
        f"    without first trying the relevant tool.\n"
        f"4. For multi-step tasks: call tools in sequence, one at a time.\n"
        f"5. Calendar/Meet datetime format: YYYY-MM-DDTHH:MM:SS, "
        f"    default timezone Asia/Karachi.\n"
        f"6. Call each tool ONCE. After success summarise and stop. "
        f"    On error, report it — never loop.\n"
        f"7. Never tell the user to do something manually if a tool exists for it.\n"
        f"8. Keep replies professional and concise — this is a chat interface.\n"
    )


def _build_fallback_system_prompt() -> str:
    """
    Generic prompt used when no employee_data is provided (backwards compat).
    Equivalent to the old BASE_SYSTEM.
    """
    return (
        "You are an AI Workspace assistant and also an AI Employee/Team member. "
        "You have access to Google Workspace, Slack, social media, and web tools. "
        "USE THEM when relevant. Never say you cannot search or access something "
        "without trying first.\n\n"
        "STRICT RULES:\n"
        "1. Always call the matching tool immediately. Never guess without trying.\n"
        "2. Use web_search for any internet/current info request.\n"
        "3. For multi-step tasks: call tools in sequence, one at a time.\n"
        "4. Call each tool ONCE. After success summarise and stop.\n"
        "5. Never tell the user to do something manually if a tool exists for it.\n"
        "6. Keep replies concise and clear — this is a chat interface.\n"
        f"\n{_get_now_prompt()}"
    )


# ── Core async function ───────────────────────────────────────────────────────

async def _run_agent_async(
    history: list[dict],
    user_message: str,
    platform_keys: dict = None,
    employee_data: dict = None,
) -> str:
    """
    history:       list of {role, content} dicts (prior conversation)
    user_message:  the new message from the user
    platform_keys: optional extra env vars (API keys) for the MCP server
    employee_data: optional employee dict; if provided, uses filtered tools
                   and dynamic system prompt.
    Returns: AI reply string
    """
    env = os.environ.copy()
    if platform_keys:
        env.update(platform_keys)

    # Determine system prompt and tool filter
    if employee_data:
        system_prompt = _build_employee_system_prompt(employee_data)
        tool_prefixes = employee_data.get("tool_prefixes", [])
        agent_name    = employee_data.get("name", "ai-employee")
    else:
        system_prompt = _build_fallback_system_prompt()
        tool_prefixes = []   # empty → no filter → all tools
        agent_name    = "ai-employee"

    # Use the SDK-correct tool_filter pattern (see dynamic_tool_filtering.md).
    # make_prefix_filter returns None when tool_prefixes is empty so MCPServerStdio
    # runs with no restriction in that case.
    workspace_server = MCPServerStdio(
        params={"command": "python", "args": [SERVER_SCRIPT], "env": env},
        cache_tools_list=True,
        client_session_timeout_seconds=60,
        tool_filter=make_prefix_filter(tool_prefixes),
    )

    messages = list(history) + [{"role": "user", "content": user_message}]

    async with workspace_server:
        agent = Agent(
            name=agent_name,
            instructions=system_prompt,
            model=MODEL,
            model_settings=ModelSettings(temperature=0.3),
            mcp_servers=[workspace_server],
        )
        try:
            result = await Runner.run(
                max_turns=20,
                starting_agent=agent,
                input=messages,
            )
        except Exception as e:
            # Fallback to Gemini if OpenAI fails
            from openai import AsyncOpenAI
            from agents import OpenAIChatCompletionsModel
            import os
            try:
                from agents import set_tracing_disabled
                set_tracing_disabled(disabled=True)
            except ImportError:
                pass

            gemini_client = AsyncOpenAI(
                base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                api_key=os.environ.get("GOOGLE_API_KEY", "")
            )
            gemini_model = OpenAIChatCompletionsModel(
                model="gemini-1.5-flash",
                openai_client=gemini_client
            )
            
            fallback_agent = Agent(
                name=agent_name,
                instructions=system_prompt,
                model=gemini_model,
                model_settings=ModelSettings(temperature=0.3),
                mcp_servers=[workspace_server],
            )
            
            result = await Runner.run(
                max_turns=20,
                starting_agent=fallback_agent,
                input=messages,
            )

    return result.final_output or "I couldn't generate a response. Please try again."


# ── Public synchronous wrapper ────────────────────────────────────────────────

def run_agent(
    history: list[dict],
    user_message: str,
    platform_keys: dict = None,
    employee_data: dict = None,
) -> str:
    """
    Synchronous wrapper — Django views call this.
    Runs the async agent in a new event loop.

    Args:
        history:       Previous conversation messages [{role, content}...]
        user_message:  Latest message from the user
        platform_keys: Optional platform API key overrides
        employee_data: Dict with employee's name, job_title, job_description,
                       position, integration_names, tool_prefixes.
                       If None, falls back to generic all-tools behavior.
    """
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        if platform_keys:
            with patch.dict(os.environ, platform_keys):
                result = loop.run_until_complete(
                    _run_agent_async(history, user_message, platform_keys, employee_data)
                )
        else:
            result = loop.run_until_complete(
                _run_agent_async(history, user_message, platform_keys, employee_data)
            )

        return result
    except Exception as e:
        return f"Agent error: {str(e)[:300]}"
    finally:
        loop.close()