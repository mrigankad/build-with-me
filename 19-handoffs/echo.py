# /// script
# requires-python = ">=3.11"
# dependencies = ["openai-agents==0.26.0", "python-dotenv>=1.0"]
# ///
"""Build with Me 20: Echo hands off between agents, with the OpenAI Agents SDK.

Concepts: a triage agent reads the question and hands it to a specialist.
A handoff is a transfer of the whole conversation to another agent, which then answers.
Run: uv run 19-handoffs/echo.py
     uv run 19-handoffs/echo.py "Write a two-line poem about rain."
"""
import asyncio, os, sys
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, ModelBehaviorError, ModelSettings, OpenAIChatCompletionsModel, Runner, set_tracing_disabled

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")

# 1. Tracing sends run data to OpenAI's dashboard by default. It needs an OpenAI key,
#    so switch it off to keep this episode provider-agnostic.
set_tracing_disabled(True)

# 2. Any OpenAI-compatible endpoint, through the chat completions route (not "responses").
client = AsyncOpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
model = OpenAIChatCompletionsModel(model=os.getenv("MODEL"), openai_client=client)
# Reasoning models spend tokens thinking before they speak; leave room so the reply is not cut off.
settings = ModelSettings(max_tokens=4096)

# 3. The specialists. Each one has its own instructions: a small, focused "personality".
maths = Agent(
    name="Maths",
    handoff_description="Handles arithmetic, percentages and quick calculations.",
    instructions=("You are the maths specialist. You have no tools and never hand off. "
                  "Reply with one line: the working, then the answer in bold. Never repeat tool output. Nothing else."),
    model=model,
    model_settings=settings,
)
writing = Agent(
    name="Writing",
    handoff_description="Handles poems, emails, rewrites and any creative writing.",
    instructions=("You are the writing specialist. You have no tools and never hand off. "
                  "Reply with the piece itself only, no preamble, no notes. Never repeat tool output."),
    model=model,
    model_settings=settings,
)

# 4. The triage agent does no work itself. Its only job is to choose who answers.
triage = Agent(
    name="Triage",
    instructions=("You are Echo's front desk. Do not answer questions yourself. "
                  "Numbers go to Maths with the transfer tool. Writing requests go to Writing with the transfer tool. "
                  "After a transfer, stop; the specialist answers."),
    handoffs=[maths, writing],   # the handoff tools are created from these two agents
    model=model,
    model_settings=settings,
)


def looks_like_answer(text) -> bool:
    """True for a real reply, False for an empty one or a handoff record echoed back."""
    if not text:
        return False
    low = text.lower()
    return "transfer" not in low and '"assistant"' not in low and low.strip("* ") not in {"maths", "writing"}


async def main():
    questions = sys.argv[1:] or [
        "What is 15% of 240?",
        "Write a two-line poem about rain.",
    ]
    for q in questions:
        # Open models sometimes end a turn with no text, echo the handoff record or invent a tool.
        # Retry a few times. (Caveat: gpt-oss through Ollama is not perfect at handoffs.)
        for _ in range(3):
            try:
                result = await Runner.run(triage, q)
            except ModelBehaviorError:       # the model invented a tool name; try again
                continue
            if looks_like_answer(result.final_output):
                break
        # last_agent is the agent that produced the final answer: the proof a handoff happened.
        print(f"You: {q}")
        print(f"Echo ({result.last_agent.name}): {result.final_output}\n")


if __name__ == "__main__":
    asyncio.run(main())
