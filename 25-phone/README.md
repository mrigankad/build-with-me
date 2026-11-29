# Day 26 · Echo takes phone calls
**Framework:** LiveKit Agents (`livekit-agents` 1.x) with the OpenAI plugins and Silero VAD

Call Echo's number and talk to it. It listens, answers in short spoken sentences, and waits for you to finish. The call logic also runs offline in text mode, so you can test it without a phone line.

**You'll learn:** the voice pipeline on a call (caller audio, speech to text, LLM, text to speech), why phone replies must be shorter than chat replies, and how to test a voice agent's brain without its ears and mouth.

```bash
# 1. Offline, no accounts needed: type what the caller says
uv run 25-phone/echo_phone.py text

# 2. Live phone agent. Needs the env vars below in .env
uv run 25-phone/echo_phone.py dev
```

For live mode, add to `.env`: `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` (from a LiveKit Cloud project, free tier), and `OPENAI_API_KEY` for speech (the OpenAI STT and TTS models are paid). Use `STT_MODEL`, `TTS_MODEL` and `TTS_VOICE` to change them. The chat model still comes from `BASE_URL` / `API_KEY` / `MODEL`. Connecting a phone number is done in LiveKit's SIP settings. This episode does not cover that step.

**Try this:** change `PHONE_PROMPT` so Echo speaks only in questions, then run `text` mode and see how each reply changes.
