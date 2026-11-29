"""Build with Me 01: a chatbot in about 30 lines.

Concepts: messages, roles, history, streaming.
Run: uv run 01-chatbot/chat.py
"""
import os, sys
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")  # emojis and symbols print fine on Windows too
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")

# The whole conversation lives in this list. The model has no memory of its own:
# every turn we send everything again.
messages = [{"role": "system", "content": "You are Echo, a friendly assistant. Keep answers short."}]

print("Echo is ready. Type 'quit' to stop.")
while True:
    user = input("\nYou: ").strip()
    if user.lower() in {"quit", "exit"}:
        break
    messages.append({"role": "user", "content": user})

    # stream=True gives us the answer word by word, like ChatGPT.
    stream = client.chat.completions.create(model=MODEL, messages=messages, stream=True)
    print("Echo: ", end="", flush=True)
    reply = ""
    for chunk in stream:
        if not chunk.choices:
            continue
        piece = chunk.choices[0].delta.content or ""
        print(piece, end="", flush=True)
        reply += piece
    print()

    messages.append({"role": "assistant", "content": reply})
