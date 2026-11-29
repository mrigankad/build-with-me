# Day 22 · Echo's agents debate
**Framework:** Microsoft AutoGen 0.7 (`autogen-agentchat` + `autogen-ext` OpenAI client)

Echo can now argue both sides of a question with two agents, and a neutral judge gives the verdict.

**You'll learn:** how one model becomes two debaters through the system message, how a round-robin team takes turns, why `MaxMessageTermination` is the safety stop, and how a judge reads a finished transcript.

```bash
uv run 21-debate/echo.py
uv run 21-debate/echo.py "Should small teams build with open models?"
```

**Try this:** add a third agent, `Fact-checker`, to the debate team and watch it interrupt the rounds. Then lower `MaxMessageTermination` and see how the verdict changes.
