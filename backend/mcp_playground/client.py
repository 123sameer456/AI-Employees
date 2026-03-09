"""
MCP Client — OpenAI Agents SDK + GPT-4o-mini
Single MCP server: Google Workspace (Sheets + Docs + Drive)
Run with: python client.py

Requirements:
    pip install openai-agents fastmcp mcp

Set your key:
    export OPENAI_API_KEY=your_openai_key
"""

import asyncio
import os

from agents import Agent, Runner, ModelSettings
from agents.mcp import MCPServerStdio

# ── CONFIG ────────────────────────────────────────────────────────────────────

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
if not OPENAI_API_KEY:
    raise ValueError("Set OPENAI_API_KEY environment variable first.")

os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

MODEL         = "gpt-4o-mini"
SERVER_SCRIPT = "server.py"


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
    "You are a helpful Google Workspace assistant with access to Sheets, Docs, and Drive tools. "
    "Call one or multiple tools per turn as needed. "
    "You have memory of this session — recent tool calls are shown below "
    "so you know what was already done."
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
    )

    async with workspace_server:
        print("Connected to Google Workspace MCP server.")
        print("  ✓ Google Sheets  (sheets_* tools)")
        print("  ✓ Google Docs    (docs_* tools)")
        print("  ✓ Google Drive   (drive_* tools)")
        print(f"  ✓ Model: {MODEL}")
        print("Type 'quit' to exit.\n")

        while True:
            user_input = input("You: ").strip()
            if not user_input or user_input.lower() in ("quit", "exit"):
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