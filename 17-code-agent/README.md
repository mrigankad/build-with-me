# Day 18 · Echo writes and runs code
**Framework:** Hugging Face smolagents 1.26 (`CodeAgent`) with an OpenAI-compatible model

Echo answers maths and string questions by writing a little Python program and running it in a locked-down sandbox.

**You'll learn:** why a code agent beats JSON tool calls for maths, how to limit what generated code may import, and why `final_answer()` is the way the agent finishes.

```bash
uv run 17-code-agent/echo.py
uv run 17-code-agent/echo.py "Using Python, what is 2**40 divided by 7, rounded to 3 decimals?"
```

**Try this:** ask Echo to `import os` and list your folder. The sandbox refuses it. Then add `"os"` to `additional_authorized_imports` only if you understand what you are unlocking.
