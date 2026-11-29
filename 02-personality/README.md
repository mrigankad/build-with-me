# Day 3 · A personality and rules
**Framework:** LangChain (prompt templates + chains)

Echo switches between a tutor, a coach and a critic without code changes.

**You'll learn:** system prompts, prompt templates with variables, chains (`prompt | llm | parser`).

```bash
uv run 02-personality/echo.py --persona coach --language Hindi --max-words 80
```
**Try this:** add your own persona to `PERSONAS`.
