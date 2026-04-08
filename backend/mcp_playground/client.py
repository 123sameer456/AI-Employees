"""
MCP Client — OpenAI Agents SDK + GPT-4o-mini
Single MCP server: Google Workspace (Sheets + Docs + Drive + YouTube)
Run with: python client.py

Requirements:
    pip install openai-agents fastmcp mcp

Set your key:
    export OPENAI_API_KEY=your_openai_key
"""

import asyncio
from dotenv import load_dotenv, find_dotenv

# Load environment variables — searches current dir and all parent dirs
load_dotenv(find_dotenv(usecwd=False, raise_error_if_not_found=False))
import os
from concurrent.futures import ThreadPoolExecutor

from agents import Agent, Runner, ModelSettings
from agents.mcp import MCPServerStdio


from datetime import datetime, timezone, timedelta

def _get_now_prompt() -> str:
    """
    Returns a formatted current time string injected into the system prompt.
    Updates dynamically every time the agent processes a turn.
    """
    now_utc = datetime.now(timezone.utc)
    now_khi = now_utc + timedelta(hours=5)  # Asia/Karachi is always UTC+5
    
    return (
        f"🕒 CURRENT REFERENCE TIME:\n"
        f"  UTC: {now_utc.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"  Asia/Karachi: {now_khi.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Use this as your 'now' for scheduling. Meta APIs require UTC Unix timestamps."
    )


# ── CONFIG ────────────────────────────────────────────────────────────────────

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
if not OPENAI_API_KEY:
    raise ValueError("Set OPENAI_API_KEY environment variable first.")

os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

MODEL         = "gpt-4o-mini"
SERVER_SCRIPT = "server.py"

# Run input() in a thread so the asyncio event loop + MCP subprocess
# stdout never interferes with the terminal prompt
_executor = ThreadPoolExecutor(max_workers=1)

async def async_input(prompt: str) -> str:
    """Non-blocking input that works safely alongside asyncio + subprocesses."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, lambda: input(prompt))


# ── MEMORY ────────────────────────────────────────────────────────────────────

class ConversationMemory:
    """
    Stores conversation history and a rolling summary of recent tool calls.
    Injected into the agent's instructions each turn so it always knows
    what tools it called before and what came back.
    """

    def __init__(self):
        self.history: list[dict] = []
        self.tool_log: list[str] = []

    def add(self, role: str, content: str):
        self.history.append({"role": role, "content": content})

    def log_tool(self, name: str, args, result):
        self.tool_log.append(f"  {name}({args}) → {result}")

    def context_block(self) -> str:
        if not self.tool_log:
            return ""
        return "Recent tool calls (for context):\n" + "\n".join(self.tool_log[-6:])

    def messages_for_runner(self) -> list[dict]:
        return list(self.history)


# ── SYSTEM PROMPT ─────────────────────────────────────────────────────────────

BASE_SYSTEM = (
    "You are an AI Workspace assistant. You have access to the following tools — "
    "USE THEM. Never say you cannot search, send, create, or access something without trying the tool first.\n\n"
    "AVAILABLE TOOLS:\n"
    "  sheets_*   — Google Sheets: read, write, create spreadsheets\n"
    "  docs_*     — Google Docs: create, edit, read documents\n"
    "  drive_*    — Google Drive: list, search, move, share files\n"
    "  youtube_*  — YouTube: search videos, manage channel, comments\n"
    "  gmail_*    — Gmail: send, read, search, reply to emails\n"
    "  calendar_* — Google Calendar: create events, check schedule\n"
    "  forms_*    — Google Forms: create forms, read responses\n"
    "  meet_*     — Google Meet: create meeting links, invite attendees\n"
    "  slack_*    — Slack: send messages, DMs, manage channels, mention users\n"
    "  web_*      — Internet: search web, read URLs, research topics, get news\n"
    "  fb_*       — Facebook: create, schedule, delete posts; manage comments, insights\n"
    "  ig_*       — Instagram: create, schedule photo/video posts; manage comments, insights\n"
    "  threads_*  — Threads: post and manage content\n"
    "  linkedin_* — LinkedIn: post updates, manage profile\n"
    "  nanobana_* / openai_* — Image generation\n\n"
    "MULTI-IMAGE POSTING TOOLS (use these when user provides 2+ images for ONE post):\n"
    "  ig_create_carousel_post(image_urls, caption)      — Instagram: ONE post with multiple images as carousel\n"
    "  fb_create_multi_image_post(image_urls, message)   — Facebook: ONE post with multiple images\n"
    "  linkedin_create_image_post(image_urls, text)      — LinkedIn: ONE post with multiple images\n"
    "  threads_post_carousel(items, text)                — Threads: ONE post with multiple images\n\n"
    "STRICT RULES — always follow these:\n"
    "1. ALWAYS call the matching tool immediately. Never guess, never refuse without trying.\n"
    "2. web_search / web_research_topic / web_search_news — use these for ANY internet/current info request. "
    "   NEVER say you cannot access the internet.\n"
    "3. slack_send_message — for channel messages. slack_send_dm — for private messages.\n"
    "4. For multi-step tasks (search → format → post): call tools in sequence, one at a time.\n"
    "5. Calendar/Meet datetime format: YYYY-MM-DDTHH:MM:SS, default timezone Asia/Karachi.\n"
    "6. Call each tool ONCE. After success summarise and stop. On error report it — never loop.\n"
    "7. Never tell the user to do something manually if a tool exists for it.\n"
    "8. CRITICAL — MULTI-IMAGE RULE: When the user provides 2 or more image URLs and wants them "
    "   in a SINGLE post, you MUST call the carousel/multi-image tool ONCE with ALL URLs in a list. "
    "   NEVER call ig_create_photo_post, threads_post_image, or fb_create_post multiple times for "
    "   the same set of images. Examples:\n"
    "   - User gives 3 URLs for Instagram → call ig_create_carousel_post ONCE with image_urls=[url1, url2, url3]\n"
    "   - User gives 3 URLs for Facebook → call fb_create_multi_image_post ONCE with image_urls=[url1, url2, url3]\n"
    "   - User gives 3 URLs for Threads → call threads_post_carousel ONCE with items=[{type:IMAGE,url:url1}, ...]\n"
    "   - User gives 3 URLs for LinkedIn → call linkedin_create_image_post ONCE with image_urls=[url1, url2, url3]\n"
    "9. SCHEDULING NOTES: scheduled_time accepts ISO string ('2026-04-12T14:00:00') or Unix timestamp. "
    "   Meta APIs use UTC — convert Asia/Karachi times by subtracting 5 hours.\n"
    f"\n{_get_now_prompt()}"
)


def build_instructions(memory: ConversationMemory) -> str:
    ctx = memory.context_block()
    return f"{BASE_SYSTEM}\n\n{ctx}" if ctx else BASE_SYSTEM


# ── MAIN ──────────────────────────────────────────────────────────────────────

async def main():
    memory = ConversationMemory()

    workspace_server = MCPServerStdio(
        params={"command": "python", "args": [SERVER_SCRIPT]},
        cache_tools_list=True,
        client_session_timeout_seconds=60,
    )

    async with workspace_server:
        print("Connected to Google Workspace MCP server.")
        print("  ✓ Google Sheets  (sheets_* tools)")
        print("  ✓ Google Docs    (docs_* tools)")
        print("  ✓ Google Drive   (drive_* tools)")
        print("  ✓ YouTube        (youtube_* tools)")
        print("  ✓ Gmail          (gmail_* tools)")
        print("  ✓ Google Calendar (calendar_* tools)")
        print("  ✓ Google Forms    (forms_* tools)")
        print("  ✓ Google Meet     (meet_* tools)")
        print("  ✓ Slack           (slack_* tools)")
        print("  ✓ Web Browsing    (web_* tools — Tavily)")
        print("  ✓ Dropbox         (dropbox_* tools)")
        print("  ✓ Image Gen       (nanobana_* + openai_* tools)")
        print("  ✓ LinkedIn        (linkedin_* tools)")
        print("  ✓ Threads         (threads_* tools)")
        print("  ✓ Facebook        (fb_* tools)")
        print("  ✓ Instagram       (ig_* tools)")
        print("  ✓ Threads         (threads_* tools)")
        print(f"  ✓ Model: {MODEL}")
        print("Type 'quit' to exit.\n")

        while True:
            try:
                user_input = (await async_input("You: ")).strip()
            except (EOFError, KeyboardInterrupt):
                print("\nBye!")
                break

            # Skip blank lines — never exit on empty input
            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit"):
                print("Bye!")
                break

            memory.add("user", user_input)

            agent = Agent(
                name="workspace-assistant",
                instructions=build_instructions(memory),
                model=MODEL,
                model_settings=ModelSettings(temperature=0.3),
                mcp_servers=[workspace_server],
            )

            try:
                # ✅ Fixed (use keyword args consistently):
                result = await Runner.run(
                    starting_agent=agent,
                    input=memory.messages_for_runner(),
                    max_turns=50,
                )
            except Exception as e:
                print(f"  Error: {str(e)[:200]}")
                continue

            for item in result.new_items:
                item_type = type(item).__name__
                if item_type == "ToolCallItem":
                    memory.log_tool(
                        getattr(item.raw_item, "name", "?"),
                        getattr(item.raw_item, "arguments", {}),
                        "(pending)"
                    )
                elif item_type == "ToolCallOutputItem":
                    if memory.tool_log:
                        last = memory.tool_log[-1]
                        if "(pending)" in last:
                            memory.tool_log[-1] = last.replace("(pending)", str(item.output))

            final_answer = result.final_output
            memory.add("assistant", final_answer)
            print(f"\nAssistant: {final_answer}\n")


if __name__ == "__main__":
    asyncio.run(main())