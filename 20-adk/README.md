# Day 21 · Google's agent kit
**Framework:** Google Agent Development Kit (`google-adk` 2.15) with a non-Google model through LiteLLM

Echo now runs on Google's ADK, with a word-count tool, and talks to any OpenAI-compatible model from `.env`.

**You'll learn:** how an ADK `Agent` wraps instructions, a model and plain Python tools, how a `Runner` streams events from a session, and how `LiteLlm` points ADK at a non-Google endpoint.

```bash
uv run 20-adk/echo.py
uv run 20-adk/echo.py "How many words are in: the quick brown fox?"
```

**Try this:** add a `reverse_text(text)` tool and ask Echo to reverse a sentence. The docstring is what the model reads, so make it clear.
