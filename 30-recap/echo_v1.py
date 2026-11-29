# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.50", "python-dotenv>=1.0"]
# ///
"""Build with Me 30: Echo v1, everything from the month in one small app.

Skills in this file (one per earlier day):
  chat          Day 2   the OpenAI-compatible SDK
  personality   Day 3   a system prompt
  memory        Day 4   SQLite, one table, kept per user
  tools         Day 5   calculator and clock, with the tool loop
  documents     Day 6   keyword search over the files in docs/ (no embeddings needed)
Type /help inside the chat to see the list.
Run: uv run 30-recap/echo_v1.py            (chat)
     uv run 30-recap/echo_v1.py --ask "What are the opening hours?"
"""
import argparse, ast, datetime, json, operator, os, re, sqlite3, sys
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")
HERE = Path(__file__).parent
DB = HERE / "echo_v1.db"              # long term memory, survives restarts
DOCS = HERE / "docs"                  # drop your own .md or .txt files here
HISTORY = 12                          # messages sent back to the model each turn (keeps it cheap)

SYSTEM = "You are Echo, a friendly assistant. Use tools when they help. You are the assistant for Echo Cafe. For any question about the cafe (hours, refunds, Wi-Fi, loyalty, staff rules), call search_docs first and answer only from what it returns. Keep answers short and do not use emojis."

# ---------- memory: SQLite, one row per message ----------
db = sqlite3.connect(DB)
db.execute("CREATE TABLE IF NOT EXISTS memory (user TEXT, role TEXT, content TEXT, ts TEXT)")

def remember(user: str, role: str, content: str):
    db.execute("INSERT INTO memory VALUES (?, ?, ?, ?)",
               (user, role, content, datetime.datetime.now().isoformat(timespec="seconds")))
    db.commit()

def recall(user: str) -> list:
    rows = db.execute("SELECT role, content FROM memory WHERE user = ? ORDER BY rowid DESC LIMIT ?",
                      (user, HISTORY)).fetchall()
    return [{"role": r, "content": c} for r, c in reversed(rows)]

def forget(user: str):
    db.execute("DELETE FROM memory WHERE user = ?", (user,))
    db.commit()

# ---------- tools: the hands ----------
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}

def calculate(expression: str) -> str:
    """Safe maths. We walk the parsed expression ourselves, because eval() would run anything."""
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.operand))
        raise ValueError("only numbers and + - * / ** are allowed")
    try:
        return str(ev(ast.parse(expression, mode="eval").body))
    except Exception as e:
        return f"Error: {e}"

def get_time() -> str:
    return datetime.datetime.now().strftime("%A %d %B %Y, %H:%M")

# ---------- documents: keyword search (Day 6 used a library, this keeps it to plain Python) ----------
def search_docs(query: str) -> str:
    """Score each paragraph by how many query words it contains, return the best three."""
    words = {w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) > 2}
    scored = []
    for path in sorted(DOCS.glob("*")):
        if path.suffix not in {".md", ".txt"}:
            continue
        for para in path.read_text(encoding="utf-8").split("\n\n"):
            hits = len(words & set(re.findall(r"[a-z0-9]+", para.lower())))
            if hits:
                scored.append((hits, path.name, para.strip()))
    if not scored:
        return "No matching text in the documents."
    scored.sort(key=lambda s: -s[0])
    return "\n\n".join(f"[{name}] {para}" for _, name, para in scored[:3])

TOOLS = {"calculate": calculate, "get_time": get_time, "search_docs": search_docs}
SCHEMAS = [
    {"type": "function", "function": {"name": "calculate", "description": "Evaluate a maths expression like '23*17+4'",
        "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}}},
    {"type": "function", "function": {"name": "get_time", "description": "Current local date and time",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "search_docs", "description": "Find text in the user's documents",
        "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
]

# ---------- the brain: the tool loop from Day 5 ----------
def ask(user: str, question: str) -> str:
    messages = [{"role": "system", "content": SYSTEM}, *recall(user), {"role": "user", "content": question}]
    for _ in range(4):
        msg = client.chat.completions.create(model=MODEL, messages=messages, tools=SCHEMAS).choices[0].message
        if not msg.tool_calls:
            answer = msg.content or ""
            remember(user, "user", question)
            remember(user, "assistant", answer)
            return answer
        messages.append(msg.model_dump(exclude_none=True))
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            fn = TOOLS.get(call.function.name)
            try:
                result = fn(**args) if fn else f"Error: unknown tool {call.function.name}"
            except TypeError as e:              # the model sent arguments the tool does not take
                result = f"Error: bad arguments ({e})"
            print(f"  [tool] {call.function.name}({args}) -> {result.splitlines()[0][:70]}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
    return "I tried too many tools. Can you rephrase?"

HELP = """Echo v1 skills:
  chat        talk to Echo in plain language
  memory      Echo remembers this user between runs (SQLite)
  calculator  exact maths, e.g. "what is 23*17+4?"
  clock       "what time is it?"
  documents   answers from the files in 30-recap/docs
Commands: /help   /forget (wipe this user's memory)   /quit"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="me")
    ap.add_argument("--ask", help="ask one question and exit")
    args = ap.parse_args()
    if args.ask:
        print("Echo:", ask(args.user, args.ask))
        return
    print("Echo v1 is ready. Type /help for the skills, /quit to stop.")
    while (q := input("\nYou: ").strip()) not in {"/quit", "quit", "exit"}:
        if not q:
            continue
        if q == "/help":
            print(HELP)
        elif q == "/forget":
            forget(args.user)
            print("Memory wiped for", args.user)
        else:
            print("Echo:", ask(args.user, q))

if __name__ == "__main__":
    main()
