# Day 5 · Echo gets hands
**Framework:** plain OpenAI-compatible SDK with function calling

Echo can now check live weather, do exact maths and read the clock.

**You'll learn:** tool schemas, the tool loop (model asks, your code runs, result goes back), why you never `eval()` model output.

```bash
uv run 04-tools/echo.py "What's the weather in Pune?"
uv run 04-tools/echo.py "What is 23*17+4, and what day is it?"
```
**Try this:** add a `flip_coin()` tool. Write the function, add its schema, add it to `TOOLS`.
