"""
team_runner.py — Multi-agent team orchestration for group chats.

Two modes:
1. Mention Mode: only @mentioned employees respond, using their own tools only.
2. Autonomous Mode: Team Lead orchestrates all employees, delegates tasks,
   and streams verbose step-by-step messages into the chat.
"""

import asyncio
import os
import re
import time
from pathlib import Path
from typing import Optional
from unittest.mock import patch

from agents import Agent, Runner, ModelSettings, function_tool
from agents.mcp import MCPServerStdio

try:
    from mcp_playground.tool_utils import make_prefix_filter, get_tool_prefixes, INTEGRATION_TOOL_MAP
except ImportError:
    from tool_utils import make_prefix_filter, get_tool_prefixes, INTEGRATION_TOOL_MAP

MODEL = "gpt-4o-mini"
SERVER_SCRIPT = str(Path(__file__).parent / "server.py")


# ── System Prompt Builders ────────────────────────────────────────────────────

def _employee_system_prompt(employee: dict) -> str:
    tools_desc = ", ".join(employee.get("tool_prefixes", [])) or "general assistance"
    integrations = ", ".join(employee.get("integration_names", [])) or "none assigned"
    return (
        f"You are {employee['name']}, an AI Employee with the role of {employee['job_title']}.\n"
        f"Your responsibilities: {employee.get('job_description', '')}\n\n"
        f"Your assigned/allowed integrations: {integrations}\n"
        f"Your tool categories: {tools_desc}\n\n"
        f"STRICT RULES:\n"
        f"1. ONLY use tools that belong to your assigned/allowed integrations.\n"
        f"2. Before calling any tool, briefly state what you are doing.\n"
        f"3. After completing the task, give a clear concise summary/keypoints.\n"
        f"4. Never claim you cannot do something without trying your tools first.\n"
        f"5. Keep responses professional and action-oriented.\n"
    )


def _tl_system_prompt(team: dict, members: list) -> str:
    members_desc = "\n".join([
        f"  - @{m['name']} ({m['job_title']}): "
        f"tools = {', '.join(m.get('integration_names', ['general']))}"
        for m in members
    ])
    return (
        f"You are the Team Lead of the {team['name']} team.\n"
        f"Team goal: {team.get('goal', 'assist users efficiently')}\n\n"
        f"YOUR TEAM:\n{members_desc}\n\n"
        f"YOUR ORCHESTRATION RULES:\n"
        f"1. You are a MANAGER — you delegate, coordinate, and synthesize.\n"
        f"2. When delegating, ALWAYS use '@Name' in your reasoning messages.\n"
        f"3. Select the RIGHT employee based on their integrations/tools.\n"
        f"4. Show your thinking: 'I'll assign this to @Alice because she has Slack access.'\n"
        f"5. For complex tasks, break into sub-tasks and assign each to the right employee.\n"
        f"6. Wait for each result, then decide what to do next.\n"
        f"7. At the end, synthesize all results into a clear summary.\n"
        f"8. Be transparent — never skip explaining which employee you're calling and why.\n"
    )


# ── Message Formatters ────────────────────────────────────────────────────────

def _uid():
    return os.urandom(4).hex()


def _verbose_msg(sender_name: str, text: str, is_system: bool = False) -> dict:
    return {
        "id": f"v_{_uid()}",
        "sender": "verbose",
        "sender_name": sender_name,
        "sender_type": "verbose",
        "text": text,
        "is_verbose": True,
        "is_system": is_system,
        "ts": int(time.time() * 1000),
    }


def _employee_msg(employee: dict, text: str) -> dict:
    return {
        "id": f"e_{employee.get('id', 0)}_{_uid()}",
        "sender": f"employee_{employee.get('id', 0)}",
        "sender_name": employee["name"],
        "sender_type": "employee",
        "employee_id": employee.get("id", 0),
        "photo_url": employee.get("photo_url"),
        "text": text,
        "is_verbose": False,
        "ts": int(time.time() * 1000),
    }


# ── Core Async: Single Employee Agent ─────────────────────────────────────────

async def _run_employee_async(
    employee: dict,
    task: str,
    history: list,
    platform_keys: dict,
) -> str:
    env = os.environ.copy()
    env.update(platform_keys)

    # Use the SDK-correct tool_filter pattern (see dynamic_tool_filtering.md).
    # make_prefix_filter returns None when allowed_prefixes is empty → all tools visible.
    server = MCPServerStdio(
        params={"command": "python", "args": [SERVER_SCRIPT], "env": env},
        cache_tools_list=True,
        client_session_timeout_seconds=60,
        tool_filter=make_prefix_filter(employee.get("tool_prefixes", [])),
    )

    messages = list(history) + [{"role": "user", "content": task}]

    async with server:
        agent = Agent(
            name=employee["name"],
            instructions=_employee_system_prompt(employee),
            model=MODEL,
            model_settings=ModelSettings(temperature=0.2),
            mcp_servers=[server],
        )
        try:
            result = await Runner.run(starting_agent=agent, input=messages, max_turns=10)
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
                name=employee["name"],
                instructions=_employee_system_prompt(employee),
                model=gemini_model,
                model_settings=ModelSettings(temperature=0.2),
                mcp_servers=[server],
            )
            result = await Runner.run(starting_agent=fallback_agent, input=messages, max_turns=10)

    return result.final_output or f"@{employee['name']} completed the task."


# ── Mention Mode ──────────────────────────────────────────────────────────────

async def _mention_mode_async(
    history: list,
    user_message: str,
    mentioned_employees: list,
    platform_keys: dict,
) -> list:
    output = []

    for emp in mentioned_employees:
        output.append(_verbose_msg(
            emp["name"],
            f"📩 @{emp['name']} received the request and is now working on it...",
            is_system=True,
        ))

        # Isolate the message for this specific employee by removing other mentions.
        # This prevents the LLM from trying to fulfill the prompt for everyone else.
        isolated_message = user_message
        for other_emp in mentioned_employees:
            if other_emp["id"] != emp["id"]:
                # Remove full name mention
                pattern_full = re.compile(rf"@{re.escape(other_emp['name'])}\b", re.IGNORECASE)
                isolated_message = pattern_full.sub("", isolated_message)
                
                # Remove first name mention
                first_name = other_emp['name'].split(" ")[0]
                pattern_first = re.compile(rf"@{re.escape(first_name)}\b", re.IGNORECASE)
                isolated_message = pattern_first.sub("", isolated_message)
                
        # Clean up any double spaces left behind
        isolated_message = " ".join(isolated_message.split())

        try:
            reply = await _run_employee_async(emp, isolated_message, history, platform_keys)
            output.append(_employee_msg(emp, reply))
        except Exception as e:
            output.append(_employee_msg(
                emp,
                f"I encountered an error while working on this task: {str(e)[:200]}"
            ))

    return output


# ── Autonomous Mode (TL Orchestrator) ─────────────────────────────────────────

async def _autonomous_mode_async(
    history: list,
    user_message: str,
    team: dict,
    team_members: list,
    team_lead: dict,
    platform_keys: dict,
) -> list:
    output = []
    tl_name = team_lead["name"] if team_lead else "Team Lead"

    output.append(_verbose_msg(
        tl_name,
        f"🚀 @{tl_name} is analyzing the request and planning task delegation...",
        is_system=True,
    ))

    # Build a Python function tool for each team member
    def _make_employee_tool(emp):
        async def delegate_to_employee(task: str) -> str:
            """Call this team member to perform a task using their specialized tools."""
            output.append(_verbose_msg(
                tl_name,
                f"🤖 @{tl_name} → @{emp['name']}: \"{task[:120]}{'...' if len(task) > 120 else ''}\"",
            ))
            output.append(_verbose_msg(
                emp["name"],
                f"⚙️ @{emp['name']} is now working on the assigned task...",
                is_system=True,
            ))

            try:
                result = await _run_employee_async(
                    employee=emp,
                    task=task,
                    history=[],  # fresh context for sub-tasks
                    platform_keys=platform_keys,
                )
                preview = result[:160] + ("..." if len(result) > 160 else "")
                output.append(_verbose_msg(
                    emp["name"],
                    f"✅ @{emp['name']} completed: {preview}",
                ))
                output.append(_employee_msg(emp, result))
                return result
            except Exception as exc:
                err = str(exc)[:200]
                output.append(_verbose_msg(
                    emp["name"],
                    f"❌ @{emp['name']} error: {err}",
                ))
                return f"Error: {err}"

        # Required metadata so the Agents SDK wraps this correctly
        safe_name = re.sub(r"[^a-z0-9_]", "_", emp["name"].lower())
        delegate_to_employee.__name__ = f"call_{safe_name}"
        integrations_str = ", ".join(emp.get("integration_names", ["general tools"]))
        delegate_to_employee.__doc__ = (
            f"Delegate a task to @{emp['name']} ({emp['job_title']}). "
            f"Integrations available: {integrations_str}. "
            f"Pass the complete task description in the 'task' argument."
        )
        return function_tool(delegate_to_employee)

    employee_tools = [_make_employee_tool(m) for m in team_members]

    tl_agent = Agent(
        name=tl_name,
        instructions=_tl_system_prompt(team, team_members),
        model=MODEL,
        model_settings=ModelSettings(temperature=0.3),
        tools=employee_tools,
    )

    messages = list(history) + [{"role": "user", "content": user_message}]

    try:
        result = await Runner.run(
            starting_agent=tl_agent,
            input=messages,
            max_turns=30,
        )
        final_text = result.final_output or "All tasks completed."
        output.append(_employee_msg(
            {
                "id": team_lead.get("id", 0) if team_lead else 0,
                "name": tl_name,
                "photo_url": team_lead.get("photo_url") if team_lead else None,
            },
            final_text,
        ))
    except Exception as e:
        output.append(_verbose_msg(
            tl_name,
            f"❌ Error during orchestration: {str(e)[:300]}",
            is_system=True,
        ))

    return output


# ── Public Synchronous Wrappers ───────────────────────────────────────────────

def run_team_mention_mode(
    history: list,
    user_message: str,
    mentioned_employees: list,
    platform_keys: dict,
) -> list:
    """Synchronous entry point for Mention Mode. Returns list of message dicts."""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        with patch.dict(os.environ, platform_keys):
            return loop.run_until_complete(
                _mention_mode_async(history, user_message, mentioned_employees, platform_keys)
            )
    except Exception as e:
        return [_verbose_msg("System", f"Mention mode error: {str(e)[:300]}", is_system=True)]
    finally:
        loop.close()


def run_team_autonomous_mode(
    history: list,
    user_message: str,
    team: dict,
    team_members: list,
    team_lead: dict,
    platform_keys: dict,
) -> list:
    """Synchronous entry point for Autonomous Mode. Returns list of message dicts."""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        with patch.dict(os.environ, platform_keys):
            return loop.run_until_complete(
                _autonomous_mode_async(
                    history, user_message, team, team_members, team_lead, platform_keys
                )
            )
    except Exception as e:
        return [_verbose_msg("System", f"Autonomous mode error: {str(e)[:300]}", is_system=True)]
    finally:
        loop.close()
