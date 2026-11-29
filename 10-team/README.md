# Day 11 · Echo gets a team of helpers
**Framework:** CrewAI

Echo now runs a small crew: a researcher checks facts with a tool, then a writer turns them into a short brief.

**You'll learn:** agents with roles, tasks with a clear "done", passing one task's output to the next, and pointing CrewAI at any OpenAI-compatible provider.

```bash
uv run 10-team/echo.py "Solar power in India"
uv run 10-team/echo.py "Zorblax quantum toaster"
```
The second topic has no Wikipedia article, so the crew should say the search found nothing instead of inventing facts.

**Try this:** add a third agent, an editor with a `goal` of cutting the brief to 80 words, and put it last in `Crew(...)` with its own task.
