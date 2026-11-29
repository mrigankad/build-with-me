# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=1.2,<2", "openai>=1.50", "python-dotenv>=1.0"]
# ///
"""Build with Me 09: Echo plugs into any app with MCP.

Concepts: an MCP client starts a server, asks it for its tools (discovery), converts
them to the model's tool format, and runs the same tool loop as Day 5, except the
tools now live in another process.
Run: uv run 09-mcp/echo.py "Remember that the demo is on Friday"
"""
import asyncio, json, os, sys
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
llm = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")
SERVER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes_server.py")


def to_model_tools(mcp_tools) -> list[dict]:
    """MCP and OpenAI both describe tools as name + description + JSON schema.
    The only change is the wrapper shape, so the conversion is one line per tool."""
    return [{"type": "function", "function": {
                "name": t.name, "description": t.description or "", "parameters": t.inputSchema}}
            for t in mcp_tools]


async def ask(session: ClientSession, tools: list[dict], messages: list) -> str:
    for _ in range(5):                                   # safety limit, same as Day 5
        reply = llm.chat.completions.create(model=MODEL, messages=messages, tools=tools)
        msg = reply.choices[0].message
        if not msg.tool_calls:
            messages.append({"role": "assistant", "content": msg.content})
            return msg.content
        messages.append(msg.model_dump(exclude_none=True))
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            # The tool runs in the server process. We send the request over stdio and wait.
            result = await session.call_tool(call.function.name, args)
            text = "\n".join(c.text for c in result.content if c.type == "text")
            print(f"  [mcp] {call.function.name}({args}) -> {text}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": text})
    return "I tried too many tools. Can you rephrase?"


async def main():
    # Start the server as a child process. sys.executable reuses this script's environment,
    # which already has the mcp package. Any other host would run: uv run --script notes_server.py
    params = StdioServerParameters(command=sys.executable, args=[SERVER])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()                   # handshake: both sides agree on the protocol
            found = await session.list_tools()           # discovery: Echo learns what exists
            tools = to_model_tools(found.tools)
            names = ", ".join(t["function"]["name"] for t in tools)
            print(f"Echo discovered {len(tools)} tools over MCP: {names}")
            messages = [{"role": "system", "content": "You are Echo. Use the notes tools when the user "
                                                      "asks you to remember, note or list things. Keep answers short."}]
            if len(sys.argv) > 1:                        # one-shot: uv run 09-mcp/echo.py "question"
                messages.append({"role": "user", "content": " ".join(sys.argv[1:])})
                print("Echo:", await ask(session, tools, messages))
                return
            print("Type 'quit' to stop.")
            while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
                messages.append({"role": "user", "content": q})
                print("Echo:", await ask(session, tools, messages))


if __name__ == "__main__":
    asyncio.run(main())
