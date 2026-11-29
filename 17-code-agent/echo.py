# /// script
# requires-python = ">=3.11"
# dependencies = ["smolagents[openai]==1.26.0", "python-dotenv>=1.0"]
# ///
"""Build with Me 18: Echo writes and runs code, with Hugging Face smolagents.

Concepts: a CodeAgent writes Python instead of filling in JSON tool calls,
runs that Python in a restricted sandbox, and reads back what it printed or returned.
Run: uv run 17-code-agent/echo.py
     uv run 17-code-agent/echo.py "Using Python, what is 2**40 divided by 7, rounded to 3 decimals?"
"""
import os, sys
from dotenv import load_dotenv
from smolagents import CodeAgent, OpenAIServerModel

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")

# 1. The brain: any OpenAI-compatible endpoint, the same three .env variables as every episode.
model = OpenAIServerModel(model_id=os.getenv("MODEL"), api_base=os.getenv("BASE_URL"),
                          api_key=os.getenv("API_KEY"))

# 2. The agent. It has no tools: its only "hands" are the Python it writes.
agent = CodeAgent(
    tools=[],
    model=model,
    # Sandbox rule: only these imports work. `import os`, `open()` and friends are refused.
    additional_authorized_imports=["math", "statistics", "re", "json"],
    executor_type="local",           # smolagents' own restricted interpreter, no shell access
    code_block_tags="markdown",      # ask for ```python blocks; this model follows that format best
    max_steps=8,                     # safety limit: stop if the model keeps retrying
)

# Each task spells out the maths and the finishing call, so the model's code has a clear end.
DEFAULT_TASKS = [
    "Write Python code in a ```python block to find the population standard deviation and the mean "
    "of [12, 7, 3, 18, 9, 21], each rounded to 2 decimals, then pass both to final_answer().",
    "Write Python code in a ```python block that reverses each word in 'build with me' and counts "
    "the vowels in the result, then pass both to final_answer().",
]

if __name__ == "__main__":
    tasks = [" ".join(sys.argv[1:])] if len(sys.argv) > 1 else DEFAULT_TASKS
    for task in tasks:
        print(f"\nYou: {task}")
        answer = agent.run(task)     # returns whatever was passed to final_answer() in the code
        print("Echo:", answer)
