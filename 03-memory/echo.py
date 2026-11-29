"""Build with Me 03: Echo remembers you, even after a restart.

Concepts: short term memory (the chat), long term memory (saved to SQLite),
sessions, and trimming history so it fits the context window.
Run: uv run 03-memory/echo.py --user mriganka
"""
import argparse, json, os, sqlite3, sys
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import trim_messages
from langchain_core.runnables import RunnableLambda
from langchain_core.messages import HumanMessage, AIMessage, messages_from_dict, messages_to_dict

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")  # emojis and symbols print fine on Windows too
DB = "echo_memory.db"

llm = ChatOpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"), model=os.getenv("MODEL"))

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are Echo, a friendly assistant. Use what you remember about the user. Keep answers short."),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

# Keep only the last 20 messages so long chats never overflow the context window.
trim = trim_messages(max_tokens=20, token_counter=len, strategy="last", start_on="human")

def keep_recent(inputs):
    return {**inputs, "history": trim.invoke(inputs["history"])}

chain = RunnableLambda(keep_recent) | prompt | llm | StrOutputParser()

# Long term memory: one table, one row per message, one session per user.
db = sqlite3.connect(DB)
db.execute("CREATE TABLE IF NOT EXISTS memory (user TEXT, message TEXT)")

def load(user: str):
    rows = db.execute("SELECT message FROM memory WHERE user = ? ORDER BY rowid", (user,))
    return messages_from_dict([json.loads(r[0]) for r in rows])

def save(user: str, *msgs):
    db.executemany("INSERT INTO memory VALUES (?, ?)",
                   [(user, json.dumps(m)) for m in messages_to_dict(list(msgs))])
    db.commit()

def forget(user: str):
    db.execute("DELETE FROM memory WHERE user = ?", (user,)); db.commit()

def ask(user: str, question: str) -> str:
    history = load(user)                           # 1. load what we saved before
    answer = chain.invoke({"question": question, "history": history})
    save(user, HumanMessage(question), AIMessage(answer))   # 2. save the new turn
    return answer

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="me")
    ap.add_argument("--ask", help="ask one question and exit")
    args = ap.parse_args()
    if args.ask:
        print(ask(args.user, args.ask))
        return
    print(f"Echo remembers '{args.user}'. Type 'quit' to stop, 'forget' to wipe memory.")
    while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
        if q.lower() == "forget":
            forget(args.user); print("Memory wiped."); continue
        print("Echo:", ask(args.user, q))

if __name__ == "__main__":
    main()
