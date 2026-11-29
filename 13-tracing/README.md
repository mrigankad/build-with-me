# Day 14 · Echo watched and costed
**Framework:** Langfuse (optional, when keys are set) with a local trace log that always works

Every answer Echo gives is recorded with its input, output, token count, latency and estimated cost, so you can see what each question really costs.

**You'll learn:** tracing a model call, reading token usage, estimating cost from price per million tokens, and why a local log comes first while Langfuse stays optional.

```bash
uv run 13-tracing/echo.py "What is tracing?"      # chat, then see the table
uv run 13-tracing/echo.py --report                # table of every call so far
```
Every call is written to `13-tracing/traces.jsonl`. For Langfuse, add `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` to `.env` (and `LANGFUSE_HOST` for a self-hosted server). Costs show as `unpriced` until you add prices: set `PRICE_IN` and `PRICE_OUT` (USD per million tokens) in `.env`.

**Try this:** set `PRICE_IN` and `PRICE_OUT` to your provider's prices, ask five questions, and check the TOTAL row against your provider's usage page.
