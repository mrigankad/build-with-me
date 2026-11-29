# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "livekit-agents>=1.0",
#   "livekit-plugins-openai>=1.0",
#   "livekit-plugins-silero>=1.0",
#   "openai>=1.50",
#   "python-dotenv>=1.0",
# ]
# ///
"""Build with Me 25: Echo takes phone calls. LiveKit Agents.

Two modes, one brain:
  live     the phone call. LiveKit streams caller audio in, speech to text (STT)
           turns it into text, Echo's brain (LLM) answers, text to speech (TTS)
           speaks it back. Needs a LiveKit Cloud project and STT/TTS keys.
  text     an offline simulation of the same turns, typed in the terminal. It uses the
           same PHONE_PROMPT and the same CallBrain, so you can test the logic with
           only the chat model from .env.

Run offline: uv run 25-phone/echo_phone.py text
Run live:    uv run 25-phone/echo_phone.py dev     (see README for the env vars)
"""
import os, sys
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")

# A phone caller hears each reply once, in order, with no way to scroll back.
# So the prompt asks for short sentences, no lists, and one question at a time.
PHONE_PROMPT = (
    "You are Echo, answering a phone call. Your words are spoken aloud. "
    "Use one to three short sentences. No lists, markdown, emojis or symbols. "
    "Ask at most one question per reply. If you do not know something, say so. "
    "You cannot transfer calls, book appointments or see the caller."
)
MAX_TURNS_KEPT = 10     # old turns are dropped so the prompt stays small and fast


class CallBrain:
    """Holds one call's history and turns each caller sentence into a spoken reply.

    This class is the part that is the same in text mode and live mode.
    """

    def __init__(self):
        self.client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
        self.model = os.getenv("MODEL")
        self.history = [{"role": "system", "content": PHONE_PROMPT}]

    def respond(self, caller_text: str) -> str:
        self.history.append({"role": "user", "content": caller_text})
        # system prompt + the last N turns
        messages = self.history[:1] + self.history[1:][-MAX_TURNS_KEPT:]
        reply = self.client.chat.completions.create(model=self.model, messages=messages, max_tokens=600)
        answer = (reply.choices[0].message.content or "").strip()
        self.history.append({"role": "assistant", "content": answer})
        return answer


def text_mode():
    """Offline simulation: type what the caller says. No audio, no phone number."""
    brain = CallBrain()
    print("Call simulation started. Type what the caller says. 'hangup' ends the call.")
    print("Echo: " + brain.respond("(The phone rings and the caller says hello.)"))
    while True:
        try:
            line = input("Caller: ").strip()
        except EOFError:                     # the caller hung up (input closed)
            break
        if line.lower() in {"hangup", "quit", "exit"}:
            break
        print("Echo: " + brain.respond(line))
    print("Echo: Thanks for calling. Goodbye.")


def live_mode():
    """The real phone agent. Imports stay here so text mode runs without LiveKit installed."""
    from livekit import agents
    from livekit.agents import Agent, AgentSession
    from livekit.plugins import openai, silero

    async def entrypoint(ctx: agents.JobContext):
        await ctx.connect()
        session = AgentSession(
            # STT and TTS are the ears and mouth. They are the only part that needs a
            # paid speech provider, so the keys come from the environment.
            stt=openai.STT(model=os.getenv("STT_MODEL", "gpt-4o-mini-transcribe")),
            tts=openai.TTS(model=os.getenv("TTS_MODEL", "gpt-4o-mini-tts"), voice=os.getenv("TTS_VOICE", "alloy")),
            # The brain can be any OpenAI-compatible chat model, same as every other episode.
            llm=openai.LLM(model=os.getenv("MODEL"), base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY")),
            vad=silero.VAD.load(),   # detects when the caller stops talking
        )
        await session.start(agent=Agent(instructions=PHONE_PROMPT), room=ctx.room)
        await session.generate_reply(instructions="Greet the caller in one short sentence.")

    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "text":
        text_mode()
    else:
        live_mode()    # "dev" or "console" are LiveKit CLI commands; they pass through to the worker
