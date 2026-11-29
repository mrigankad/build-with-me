"""Build with Me 06: Echo gets a voice.

Your browser does the listening (speech to text) and the talking (text to speech),
for free, with no extra API keys. Python only does the thinking.
Run: uv run 06-voice/server.py   then open http://localhost:8000 in Chrome or Edge.
"""
import os, sys
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from openai import OpenAI
from pydantic import BaseModel
import uvicorn

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")

# Spoken answers must be short and plain: no markdown, no lists, no emojis.
SYSTEM = ("You are Echo, a voice assistant. Your reply will be read aloud, so answer in "
          "one to three short spoken sentences. No markdown, lists, emojis or symbols. "
          "You have no tools yet: you cannot set reminders, play music, browse the web or "
          "control devices. If asked what you can do, say you can chat and answer questions.")
history = [{"role": "system", "content": SYSTEM}]

app = FastAPI()


class Turn(BaseModel):
    text: str


@app.get("/", response_class=HTMLResponse)
def page():
    return (Path(__file__).parent / "index.html").read_text(encoding="utf-8")


@app.post("/chat")
def chat(turn: Turn):
    history.append({"role": "user", "content": turn.text})
    reply = client.chat.completions.create(model=MODEL, messages=history[-20:])
    answer = reply.choices[0].message.content.strip()
    history.append({"role": "assistant", "content": answer})
    return {"answer": answer}


if __name__ == "__main__":
    print("Open http://localhost:8000 in Chrome or Edge, then press the button and talk.")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")
