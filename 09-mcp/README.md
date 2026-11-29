# Day 10 · Echo plugs into any app
**Framework:** MCP (official Python SDK, FastMCP)

Echo discovers the notes tools of a separate MCP server at runtime, then saves and reads your notes through them.

**You'll learn:** what MCP is (tools served over stdio), how a client discovers and calls tools, and how the same server can plug into any MCP host.

```bash
uv run 09-mcp/echo.py "Remember that the demo is on Friday at 4pm."
uv run 09-mcp/echo.py "What notes do I have?"
```
Echo starts `notes_server.py` itself and talks to it over stdin and stdout. Notes are saved in `09-mcp/notes.json`.

**Try this:** add a `delete_note(id)` tool to `notes_server.py` and run `echo.py` again. Echo finds the new tool without any change to the client.
