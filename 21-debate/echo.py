# /// script
# requires-python = ">=3.11"
# dependencies = ["autogen-agentchat==0.7.5", "autogen-ext[openai]==0.7.5", "python-dotenv>=1.0"]
# ///
"""Build with Me 22: Echo's agents debate, with Microsoft AutoGen.

Concepts: AssistantAgent (one role each), a team that takes turns (round robin),
a termination rule that ends the chat, and a judge that reads the transcript.
Run: uv run 21-debate/echo.py
     uv run 21-debate/echo.py "Should small teams build with open models?"
"""
import asyncio, os, sys
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.openai import OpenAIChatCompletionClient

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")

# 1. One client for every agent: any OpenAI-compatible endpoint from .env.
#    model_info tells AutoGen what the model can do. Unknown model names need it spelled out.
client = OpenAIChatCompletionClient(
    model=os.getenv("MODEL"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
    model_info={"vision": False, "function_calling": False, "json_output": False,
                "family": "unknown", "structured_output": False},
)

# 2. Two debaters: same model, different brief. The role in the system message is what makes them disagree.
pro = AssistantAgent(
    "Pro", model_client=client,
    system_message="You argue FOR the motion. Make one sharp point per turn, under 60 words. "
                   "Answer the other side's last point directly.",
)
con = AssistantAgent(
    "Con", model_client=client,
    system_message="You argue AGAINST the motion. Make one sharp point per turn, under 60 words. "
                   "Answer the other side's last point directly.",
)

# 3. A judge: no side, only a verdict. It runs AFTER the debate, on the full transcript.
judge = AssistantAgent(
    "Judge", model_client=client,
    system_message="You are a neutral judge. Read the debate and reply with: "
                   "the strongest point from each side, then a verdict in two sentences.",
)


async def main():
    question = " ".join(sys.argv[1:]) or "Is it better to learn one AI framework deeply than many quickly?"
    print(f"Motion: {question}\n")

    # 4. The debate team takes turns: Pro, Con, Pro, Con... and stops after 6 messages.
    #    MaxMessageTermination is the safety stop, so the chat can never run forever.
    debate = RoundRobinGroupChat([pro, con], termination_condition=MaxMessageTermination(7))
    result = await debate.run(task=f"Motion: {question}")

    transcript = []
    for msg in result.messages:
        if msg.source == "user":          # skip the motion itself
            continue
        transcript.append(f"{msg.source}: {msg.content}")
        print(f"{msg.source}: {msg.content}\n")

    # 5. The judge reads everything the debaters said and gives the verdict.
    verdict = await judge.run(task="Debate transcript:\n" + "\n".join(transcript))
    print("Judge:", verdict.messages[-1].content)
    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
