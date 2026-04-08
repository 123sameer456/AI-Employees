"""
agent_runner.py — callable wrapper around client.py logic.
Django calls run_agent(chat_key, history, user_message) and gets a string reply.
"""

import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv(usecwd=False, raise_error_if_not_found=False))

from agents import Agent, Runner, ModelSettings
from agents.mcp import MCPServerStdio

MODEL = "gpt-4o-mini"

# Absolute path to server.py so Django can find it regardless of cwd
SERVER_SCRIPT = str(Path(__file__).parent / "server.py")

BASE_SYSTEM = (
    "You are an AI Workspace assistant and also an AI Employee/Team member. "
    "You have access to Google Workspace, Slack, and web tools. "
    "USE THEM when relevant. Never say you cannot search or access something without trying first.\n\n"
    "AVAILABLE TOOLS:\n"
    "  sheets_*, docs_*, drive_*, youtube_*, gmail_*, calendar_*\n"
    "  slack_*, web_* (Tavily search)\n\n"
    "STRICT RULES:\n"
    "1. Always call the matching tool immediately. Never guess without trying.\n"
    "2. Use web_search for any internet/current info request.\n"
    "3. For multi-step tasks: call tools in sequence, one at a time.\n"
    "4. Call each tool ONCE. After success summarise and stop.\n"
    "5. Never tell the user to do something manually if a tool exists for it.\n"
    "6. Keep replies concise and clear — this is a chat interface."
)


from unittest.mock import patch

async def _run_agent_async(history: list[dict], user_message: str, platform_keys: dict = None) -> str:
    """
    history: list of {role, content} dicts (prior conversation)
    user_message: the new message from the user
    Returns: AI reply string
    """
    env = os.environ.copy()
    if platform_keys:
        env.update(platform_keys)

    workspace_server = MCPServerStdio(
        params={"command": "python", "args": [SERVER_SCRIPT], "env": env},
        cache_tools_list=True,
        client_session_timeout_seconds=60,
    )

    messages = list(history) + [{"role": "user", "content": user_message}]

    async with workspace_server:
        agent = Agent(
            name="ai-employee",
            instructions=BASE_SYSTEM,
            model=MODEL,
            model_settings=ModelSettings(temperature=0.3),
            mcp_servers=[workspace_server],
        )
        result = await Runner.run(
            max_turns=20,
            starting_agent=agent,
            input=messages,
        )

    return result.final_output or "I couldn't generate a response. Please try again."


def run_agent(history: list[dict], user_message: str, platform_keys: dict = None) -> str:
    """
    Synchronous wrapper — Django views call this.
    Runs the async agent in a new event loop.
    """
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Patch os.environ for the duration of the agent run in this thread
        if platform_keys:
            with patch.dict(os.environ, platform_keys):
                result = loop.run_until_complete(_run_agent_async(history, user_message, platform_keys))
        else:
            result = loop.run_until_complete(_run_agent_async(history, user_message, platform_keys))
        
        return result
    except Exception as e:
        return f"Agent error: {str(e)[:300]}"
    finally:
        loop.close()