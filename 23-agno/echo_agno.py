# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "agno>=2.0",
#   "openai>=1.50",
#   "python-dotenv>=1.0",
#   "sqlalchemy[asyncio]>=2.0",
# ]
# ///
"""Build with Me 23: Echo gets a fast agent with memory. Agno.

Concepts: an Agent with tools, a database for sessions (memory that survives a
restart), and OpenAILike, which talks to any OpenAI-compatible provider.
Run: uv run 23-agno/echo_agno.py                 (chat, remembers across restarts)
     uv run 23-agno/echo_agno.py "add buy milk"   (one question)
"""
import os, sqlite3, sys
from pathlib import Path
from dotenv import load_dotenv
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai.like import OpenAILike

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")

# One SQLite file holds two things: Agno's chat sessions and our todo table.
# *.db is in .gitignore, so this file never gets committed.
DB_FILE = str(Path(__file__).parent / "echo.db")


# ---------- 1. Tools: plain functions. Agno reads the name, type hints and docstring. ----------
def _todo_db() -> sqlite3.Connection:
    con = sqlite3.connect(DB_FILE)
    con.execute("CREATE TABLE IF NOT EXISTS todos (id INTEGER PRIMARY KEY, task TEXT, done INTEGER DEFAULT 0)")
    return con


def add_todo(task: str) -> str:
    """Add a task to the user's todo list."""
    with _todo_db() as con:
        con.execute("INSERT INTO todos (task) VALUES (?)", (task,))
    return f"Added: {task}"


def list_todos() -> str:
    """List the open tasks on the user's todo list."""
    with _todo_db() as con:
        rows = con.execute("SELECT id, task FROM todos WHERE done = 0 ORDER BY id").fetchall()
    return "\n".join(f"{i}. {t}" for i, t in rows) or "Nothing open."


# ---------- 2. The agent: one model, one tool set, one database for memory ----------
agent = Agent(
    name="Echo",
    # OpenAILike = any OpenAI-compatible endpoint. Only BASE_URL, API_KEY and MODEL change.
    model=OpenAILike(id=os.getenv("MODEL"), base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY")),
    tools=[add_todo, list_todos],
    instructions=["You are Echo, a fast helper. Keep answers to one or two plain sentences, no emojis.",
                  "Use the todo tools when the user asks about tasks."],
    # Session memory: every run is saved to SQLite, and the last few runs are
    # sent back to the model. Restart the script and Echo still knows the chat.
    db=SqliteDb(db_file=DB_FILE),
    add_history_to_context=True,
    num_history_runs=6,
    markdown=False,
)


def ask(question: str, session_id: str) -> str:
    response = agent.run(question, session_id=session_id, user_id="you")
    for call in response.tools or []:      # show which tools ran, so the loop is visible
        print(f"  [tool] {call.tool_name}({call.tool_args}) -> {str(call.result)[:60]!r}")
    return response.content


def main():
    session_id = "echo-main"               # same id = same memory, across restarts
    if len(sys.argv) > 1:
        print("Echo:", ask(" ".join(sys.argv[1:]), session_id))
        return
    print("Echo remembers this chat in 23-agno/echo.db. 'quit' to stop.")
    while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
        print("Echo:", ask(q, session_id))


if __name__ == "__main__":
    main()
