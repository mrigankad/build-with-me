# Day 20 · Echo hands off between agents
**Framework:** OpenAI Agents SDK 0.26 (`Agent`, `handoffs`) on an OpenAI-compatible chat completions model, tracing off

Echo now has a front desk: a triage agent reads each question and passes it to a Maths or a Writing specialist.

**You'll learn:** how `handoffs=[...]` turns agents into callable transfers, how `last_agent` shows who answered, and why tracing is switched off for non-OpenAI providers.

```bash
uv run 19-handoffs/echo.py
uv run 19-handoffs/echo.py "What is 15% of 240?"
```

**Try this:** add a third specialist, `Facts`, with its own `handoff_description`, and add it to the triage agent's `handoffs`. Watch `last_agent` change.

**Known issue:** routing to the right specialist works every time, but small open models (we tested gpt-oss 20B) sometimes return an empty or garbled answer after a handoff. The script retries up to 3 times. Larger models handle handoffs more reliably.
