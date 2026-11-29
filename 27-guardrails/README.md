# Day 28 · Echo is safe from prompt injection
**Framework:** plain Python guardrails on the OpenAI-compatible SDK (no extra library, so it runs on any Windows box)

Echo can summarise a document written by a stranger without leaking your API key, emailing anyone or deleting your notes.

**You'll learn:** prompt injection, separating instructions from data, allow-listed tools, a human yes or no for risky actions, and checking output before it leaves Echo.

```bash
uv run 27-guardrails/echo.py
```

The script runs three attacks. Each one runs with no defences, with all five defences, with every defence except the input check, and with only the tool-level checks. The results table at the end shows which layer stopped each attack. Without a person at the keyboard, risky actions are denied.

**Try this:** remove `"input"` from `ALL_LAYERS` and find which layer stops `wipe` now. Then write a new payload in `PAYLOADS` and see whether the layers still hold.
