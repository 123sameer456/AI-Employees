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
    "You are a Google Workspace + Social Media assistant with access to these tools:\n"
    "  - sheets_*   : Google Sheets\n"
    "  - docs_*     : Google Docs\n"
    "  - drive_*    : Google Drive\n"
    "  - youtube_*  : YouTube\n"
    "  - gmail_*    : Gmail\n"
    "  - calendar_* : Google Calendar\n"
    "  - forms_*    : Google Forms\n"
    "  - meet_*     : Google Meet\n"
    "  - threads_*  : Threads (Meta)\n\n"
    "STRICT RULES — you MUST follow these always:\n"
    "1. ALWAYS call the matching tool directly. Never say you cannot do something without trying the tool first.\n"
    "2. For Threads actions (post, reply, search, insights) ALWAYS use threads_* tools — never refuse or say there is a config issue.\n"
    "3. For posting images on Threads use threads_post_image(image_url=..., text=...).\n"
    "4. For calendar/meet events use datetime format YYYY-MM-DDTHH:MM:SS, timezone Asia/Karachi.\n"
    "5. Call each tool ONCE. After success summarise and stop. On error report it — do not loop.\n"
    "6. Never tell the user to do something manually if a tool exists for it.\n"
    "7. For threads_post_image: the image_url MUST be a direct image file URL ending in .jpg/.png/.gif/.webp. "
    "   Shutterstock, Pinterest, or webpage URLs will NOT work. If the user gives a webpage URL, "
    "   inform them it needs to be a direct image URL, and offer to post as text-only instead.\n"
    "8. For text-only Threads posts use threads_post_text. Always attempt it immediately."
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
                result = await Runner.run(
                max_turns=50,
                    starting_agent=agent,
                    input=memory.messages_for_runner(),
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