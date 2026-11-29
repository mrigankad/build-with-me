# /// script
# requires-python = ">=3.11"
# dependencies = ["google-adk[extensions]==2.15.1", "mcp", "python-dotenv>=1.0"]
# ///
"""Build with Me 21: Echo runs on Google's Agent Development Kit (ADK).

Concepts: an Agent (instructions, model, tools), a Runner that drives it,
a session that remembers the conversation, and events that stream back.
The model is NOT Google's: LiteLLM sends the call to any OpenAI-compatible endpoint from .env.
Run: uv run 20-adk/echo.py
     uv run 20-adk/echo.py "How many words are in: the quick brown fox?"
"""
import asyncio, os, sys
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
APP, USER = "echo_app", "student"


# 1. A tool is a plain Python function. ADK reads its name, type hints and docstring
#    and shows them to the model, so write the docstring for the model to read.
def word_count(text: str) -> dict:
    """Count the words in a piece of text."""
    count = len(text.split())
    print(f"  [tool] word_count -> {count}")
    return {"words": count}


# 2. The model: LiteLLM with the "openai/" prefix means "speak the OpenAI API at api_base".
#    The same three .env variables as every other episode.
model = LiteLlm(model=f"openai/{os.getenv('MODEL')}",
                api_base=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

# 3. The agent: a name, a model, an instruction and its tools.
echo = Agent(
    name="echo",
    model=model,
    instruction="You are Echo. Use word_count for any counting question. Keep answers short.",
    tools=[word_count],
)

# 4. The runner drives the agent and stores each turn in a session.
sessions = InMemorySessionService()
runner = Runner(agent=echo, app_name=APP, session_service=sessions)


async def ask(question: str, session_id: str) -> str:
    message = types.Content(role="user", parts=[types.Part(text=question)])
    answer = ""
    # run_async yields events as the agent works (model turns, tool calls, final text).
    async for event in runner.run_async(user_id=USER, session_id=session_id, new_message=message):
        if event.is_final_response() and event.content and event.content.parts:
            answer = "".join(p.text or "" for p in event.content.parts)
    return answer


async def main():
    questions = sys.argv[1:] or [
        "How many words are in: the quick brown fox jumps over the lazy dog?",
        "Thanks! And how many words in 'hello there'?",
    ]
    # One session for the whole chat, so the second question can refer back to the first.
    session = await sessions.create_session(app_name=APP, user_id=USER)
    for q in questions:
        print(f"You: {q}")
        print(f"Echo: {await ask(q, session.id)}\n")


if __name__ == "__main__":
    asyncio.run(main())
