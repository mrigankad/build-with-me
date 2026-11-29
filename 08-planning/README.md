# Day 9 · Echo plans its own steps
**Framework:** LangGraph

Echo writes a short plan, runs each step with a tool, checks its own progress and stops when the answer is ready or it runs out of steps.

**You'll learn:** graph nodes, shared state, conditional edges (a loop), and why every agent needs a max-steps limit.

```bash
uv run 08-planning/echo.py "What is 23*17+4, and what day is it today?"
uv run 08-planning/echo.py "Compute 2**3, then 3**3, then 4**3, then 5**3, then tell me the time."
```
Watch the `[act]` and `[check]` lines. They show the loop running, and the last one shows the step limit stopping it.

**Try this:** change `MAX_STEPS` to 6 and ask the 4-step question again. Then add a third tool to `TOOLS` and see if the planner starts using it.
