# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "fastapi>=0.115",
#   "uvicorn>=0.30",
#   "openai>=1.50",
#   "python-dotenv>=1.0",
#   "pydantic>=2.7",
# ]
# ///
"""Build with Me 13: Echo on the web.

A FastAPI server with a streaming /chat endpoint. The model writes tokens as they
arrive, and the server forwards each one to the browser as a Server-Sent Event.
Run: uv run 12-web/server.py   then open http://localhost:8000
"""
import json, os, sys
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from openai import OpenAI
from pydantic import BaseModel
import uvicorn

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")
PORT = int(os.getenv("PORT", "8000"))

SYSTEM = "You are Echo, a friendly assistant in a web chat. Keep answers short and clear."

app = FastAPI()


# The browser sends the whole conversation each time. We accept only user and
# assistant roles: letting the client send "system" would let it override Echo's rules.
class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]


@app.get("/", response_class=HTMLResponse)
def page():
    return (Path(__file__).parent / "index.html").read_text(encoding="utf-8")


@app.post("/chat")
def chat(req: ChatRequest):
    # Only the last 20 messages: keeps each call fast and cheap.
    history = [{"role": "system", "content": SYSTEM}]
    history += [m.model_dump() for m in req.messages[-20:]]

    def events():
        try:
            # stream=True returns chunks as the model produces them, instead of one big reply.
            stream = client.chat.completions.create(model=MODEL, messages=history, stream=True)
            for chunk in stream:
                if not chunk.choices:          # some providers send a final chunk with no choices
                    continue
                token = chunk.choices[0].delta.content
                if token:
                    # SSE format: one "data: ..." line, then a blank line. JSON keeps newlines safe.
                    yield f"data: {json.dumps({'delta': token})}\n\n"
        except Exception as e:                 # tell the page, instead of silently cutting the stream
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        yield "data: [DONE]\n\n"

    # Cache-Control and X-Accel-Buffering stop proxies from holding the stream back.
    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


if __name__ == "__main__":
    print(f"Open http://localhost:{PORT} in your browser. Ctrl+C to stop.")
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
