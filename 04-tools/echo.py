"""Build with Me 04: Echo gets hands. Tools it can call.

Concepts: function calling, tool schemas, the tool loop
(model asks for a tool, your code runs it, the result goes back to the model).
Run: uv run 04-tools/echo.py
"""
import ast, datetime, json, operator, os, sys
import httpx
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")


# ---------- 1. Plain Python functions: the "hands" ----------
def get_weather(city: str) -> str:
    """Current weather from Open-Meteo (free, no key)."""
    geo = httpx.get("https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": city, "count": 1}, timeout=10).json()
    if not geo.get("results"):
        return f"Couldn't find {city}."
    place = geo["results"][0]
    w = httpx.get("https://api.open-meteo.com/v1/forecast",
                  params={"latitude": place["latitude"], "longitude": place["longitude"],
                          "current": "temperature_2m,wind_speed_10m"}, timeout=10).json()["current"]
    return f"{place['name']}: {w['temperature_2m']}°C, wind {w['wind_speed_10m']} km/h"


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}

def calculate(expression: str) -> str:
    """Safe maths: numbers and + - * / ** only. Never use eval() on model output."""
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.operand))
        raise ValueError("only numbers and + - * / ** are allowed")
    try:
        return str(ev(ast.parse(expression, mode="eval").body))
    except Exception as e:
        return f"Error: {e}"


def get_time() -> str:
    return datetime.datetime.now().strftime("%A %d %B %Y, %H:%M")


TOOLS = {"get_weather": get_weather, "calculate": calculate, "get_time": get_time}

# ---------- 2. Describe each tool so the model knows when to use it ----------
SCHEMAS = [
    {"type": "function", "function": {
        "name": "get_weather", "description": "Current weather for a city",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}},
    {"type": "function", "function": {
        "name": "calculate", "description": "Evaluate a maths expression like '23*17+4'",
        "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}}},
    {"type": "function", "function": {
        "name": "get_time", "description": "Current local date and time",
        "parameters": {"type": "object", "properties": {}}}},
]


# ---------- 3. The tool loop ----------
def ask(messages: list) -> str:
    for _ in range(5):                       # safety limit: at most 5 rounds of tools
        reply = client.chat.completions.create(model=MODEL, messages=messages, tools=SCHEMAS)
        msg = reply.choices[0].message
        if not msg.tool_calls:               # no tool needed: this is the final answer
            messages.append({"role": "assistant", "content": msg.content})
            return msg.content
        messages.append(msg.model_dump(exclude_none=True))
        for call in msg.tool_calls:          # run every tool the model asked for
            args = json.loads(call.function.arguments or "{}")
            result = TOOLS[call.function.name](**args)
            print(f"  [tool] {call.function.name}({args}) -> {result}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
    return "I tried too many tools. Can you rephrase?"


def main():
    messages = [{"role": "system", "content": "You are Echo. Use tools when they help. Keep answers short."}]
    if len(sys.argv) > 1:                    # one-shot: uv run 04-tools/echo.py "question"
        messages.append({"role": "user", "content": " ".join(sys.argv[1:])})
        print("Echo:", ask(messages))
        return
    print("Echo has tools: weather, calculator, clock. Type 'quit' to stop.")
    while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
        messages.append({"role": "user", "content": q})
        print("Echo:", ask(messages))


if __name__ == "__main__":
    main()
