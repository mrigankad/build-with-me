# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=1.2,<2"]
# ///
"""Build with Me 09 (server): a tiny MCP server that keeps notes in notes.json.

Concepts: MCP servers expose tools. Any MCP host (Echo's client, Claude Desktop, an IDE)
can discover them and call them. The tool names and docstrings are what the model reads.
Run on its own: uv run 09-mcp/notes_server.py   (it waits for a host on stdin/stdout)
"""
import json, os
from datetime import datetime
from mcp.server.fastmcp import FastMCP

NOTES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes.json")
mcp = FastMCP("echo-notes", log_level="WARNING")  # quiet: the host reads our stdout, logs are noise


def _load() -> list[dict]:
    if not os.path.exists(NOTES_FILE):
        return []
    with open(NOTES_FILE, encoding="utf-8") as f:
        return json.load(f)


# FastMCP turns each decorated function into an MCP tool. The type hints become the input
# schema and the docstring becomes the description, so write them for the model, not for you.
@mcp.tool()
def add_note(text: str) -> str:
    """Save a short note. Use this when the user asks you to remember or note something."""
    notes = _load()
    notes.append({"id": len(notes) + 1, "text": text, "at": datetime.now().isoformat(timespec="minutes")})
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2, ensure_ascii=False)
    return f"Saved note {len(notes)}."


@mcp.tool()
def list_notes() -> str:
    """List every saved note, oldest first. Use this when the user asks what they noted."""
    notes = _load()
    if not notes:
        return "No notes yet."
    return "\n".join(f"{n['id']}. {n['text']} ({n['at']})" for n in notes)


if __name__ == "__main__":
    # Why stdio: the host starts this file as a child process and talks over stdin/stdout.
    # That is why this file must never print() to stdout. Anything printed would corrupt the protocol.
    mcp.run()
