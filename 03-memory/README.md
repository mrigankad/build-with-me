# Day 4 · Memory that survives a restart
**Framework:** LangChain + SQLite (Python's built-in `sqlite3`)

Echo remembers each user across restarts, and keeps each user's memory separate.

**You'll learn:** short term vs long term memory, sessions, trimming history to fit the context window.

```bash
uv run 03-memory/echo.py --user riya --ask "My name is Riya and I love chess."
uv run 03-memory/echo.py --user riya --ask "What do I love?"
```
**Try this:** type `forget` in chat mode to wipe a user's memory.
