import asyncio
import os
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel
try:
    from agents import set_tracing_disabled
    set_tracing_disabled(disabled=True)
except ImportError:
    pass

from dotenv import load_dotenv
load_dotenv()

async def main():
    gemini_client = AsyncOpenAI(
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        api_key=os.environ.get("GOOGLE_API_KEY")
    )
    gemini_model = OpenAIChatCompletionsModel(
        model="gemini-1.5-pro",
        openai_client=gemini_client
    )
    
    agent = Agent(name="Gemini_Test", model=gemini_model)
    result = await Runner.run(starting_agent=agent, input="Say 'hello from gemini'")
    print(result.final_output)

asyncio.run(main())
