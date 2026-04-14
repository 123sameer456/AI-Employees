
import asyncio
from dotenv import load_dotenv, find_dotenv

# Load environment variables — searches current dir and all parent dirs
load_dotenv(find_dotenv(usecwd=False, raise_error_if_not_found=False))
import os

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
if not OPENAI_API_KEY:
    raise ValueError("Set OPENAI_API_KEY environment variable first.")

os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY


# /////////////////////////////////////////////////////
from agents import enable_verbose_stdout_logging

enable_verbose_stdout_logging()
import asyncio

from agents import Agent, Runner

history_tutor = Agent(
    name="History tutor",
    handoff_description="Specialist for history questions.",
    instructions="Answer history questions clearly and concisely.",
)

math_tutor = Agent(
    name="Math tutor",
    handoff_description="Specialist for math questions.",
    instructions="Explain math step by step and include worked examples.",
)

triage_agent = Agent(
    name="Homework triage",
    instructions="Route each homework question to the right specialist.",
    handoffs=[history_tutor, math_tutor],
)


async def main() -> None:
    result = await Runner.run(
        triage_agent,
        "Who was the first president of the United States?",
       
    )
    print(result.final_output)
    # print(result.last_agent.name)
    # print(result.to_input_list)



if __name__ == "__main__":
    asyncio.run(main())
