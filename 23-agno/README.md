# Day 24 · Echo gets a fast agent with memory
**Framework:** Agno (`agno` 3.x) with `OpenAILike` and SQLite sessions

Echo keeps your todo list through a tool, and remembers the chat in SQLite, so a restart doesn't wipe the conversation.

**You'll learn:** Agno's `Agent` (model, tools, instructions in one object), `SqliteDb` for session memory with `num_history_runs`, and `OpenAILike` for any OpenAI-compatible provider.

```bash
uv run 23-agno/echo_agno.py "Add 'buy milk' to my todo list."
uv run 23-agno/echo_agno.py "What is on my list?"     # new process, same memory
uv run 23-agno/echo_agno.py                            # chat mode, type 'quit' to stop
```

The chat history and todos live in `23-agno/echo.db`. Delete the file to start fresh.

**Try this:** add a `complete_todo(task_id: int)` tool that sets `done = 1`, then tell Echo "I bought the milk".
