# Day 7 · Echo gets a voice
**Stack:** your browser's Web Speech API (ears and mouth) + FastAPI (brain)

Hold the button, talk, and Echo answers out loud. Speech to text and text to speech run in the browser, so there's nothing extra to pay for and no audio API keys.

**You'll learn:** the voice pipeline (listen, think, speak), why voice prompts must be short and plain, and why honest system prompts matter.

```bash
uv run 06-voice/server.py
# open http://localhost:8000 in Chrome or Edge and allow the microphone
```
**Try this:** change `rec.lang` in `index.html` to `hi-IN` and talk to Echo in Hindi.

Note: Firefox doesn't support browser speech recognition yet. For phone calls with pro speech models, see Day 26.
