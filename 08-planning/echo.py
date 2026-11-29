# /// script
# requires-python = ">=3.11"
# dependencies = ["langgraph>=0.2", "langchain-openai>=0.3", "python-dotenv>=1.0"]
# ///
"""Build with Me 08: Echo plans its own steps. LangGraph.

Concepts: a graph of nodes, shared state, conditional edges (a loop), a max-steps limit.
Graph: plan -> act -> check -> answer. Check sends Echo back to act while work is left.
Run: uv run 08-planning/echo.py "What is 23*17+4, and what day is it today?"
"""
import ast, datetime, operator, os, sys
from typing import TypedDict
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
# Why a limit: a planner that loops has no natural stop. Money and time run out first.
MAX_STEPS = 3
llm = ChatOpenAI(model=os.getenv("MODEL"), base_url=os.getenv("BASE_URL"),
                 api_key=os.getenv("API_KEY"), temperature=0)


# ---------- 1. Tools the act node can use (same idea as Day 5) ----------
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}

@tool
def calculate(expression: str) -> str:
    """Safe maths: numbers and + - * / ** only. Never eval() model output."""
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

@tool
def get_time() -> str:
    """Current local date and time."""
    return datetime.datetime.now().strftime("%A %d %B %Y, %H:%M")

TOOLS = {t.name: t for t in [calculate, get_time]}
# tool_choice="required": this node must pick a tool every time. Without it the model may just talk.
llm_with_tools = llm.bind_tools(list(TOOLS.values()), tool_choice="required")


# ---------- 2. State: the notebook every node reads and writes ----------
class State(TypedDict):
    question: str
    plan: list[str]      # the steps the planner wrote
    next_step: int       # index of the step act runs next
    results: list[str]   # what each step found, in order
    steps_used: int      # how many act runs happened (for MAX_STEPS)
    done: bool           # set by check: true means go answer
    answer: str


# ---------- 3. Nodes: each one does one job and returns only what changed ----------
def plan(state: State) -> dict:
    """Write a short numbered plan first, so the rest of the run is visible and checkable."""
    reply = llm.invoke([
        SystemMessage(content="Write a plan of at most 4 short numbered steps. Each step is ONE action "
                              "and carries its own exact numbers, e.g. 'Compute 23*17+4' or 'Get the current date'. "
                              "Steps are only maths or clock checks, never a final answer. No prose."),
        HumanMessage(content=state["question"]),
    ])
    steps = [line.split(".", 1)[1].strip() for line in reply.content.splitlines()
             if line.strip()[:1].isdigit() and "." in line]
    return {"plan": steps[:4] or [state["question"]], "next_step": 0}


def act(state: State) -> dict:
    """Run ONE plan step. The model picks a tool, our code runs it, and the result is kept."""
    step = state["plan"][state["next_step"]]
    reply = llm_with_tools.invoke([
        SystemMessage(content="Do this one step by calling ONE tool. calculate(expression) is for maths. "
                              "get_time() is for the date or clock. Never use get_time for maths."),
        # Only the step, not the whole question: a long question pulls the model off the tool it needs.
        HumanMessage(content=step),
    ])
    found = []
    for call in reply.tool_calls:                      # same tool loop as Day 5, one round per step
        result = TOOLS[call["name"]].invoke(call["args"])
        found.append(f"{call['name']}({call['args']}) = {result}")
    print(f"  [act] step {state['next_step'] + 1}: {step} -> {found or 'no tool used'}")
    return {"results": state["results"] + (found or ["no tool used"]),
            "next_step": state["next_step"] + 1,
            "steps_used": state["steps_used"] + 1}


def check(state: State) -> dict:
    """Decide if we are done. Hard stops first (no steps left, budget spent), then ask the model."""
    if state["next_step"] >= len(state["plan"]) or state["steps_used"] >= MAX_STEPS:
        print(f"  [check] stop: {'plan finished' if state['next_step'] >= len(state['plan']) else 'max steps reached'}")
        return {"done": True}
    reply = llm.invoke([
        SystemMessage(content="Reply with one word. DONE if the results already answer the question, "
                              "otherwise MORE."),
        HumanMessage(content=f"Question: {state['question']}\nResults so far:\n"
                             + "\n".join(state["results"])),
    ])
    verdict = reply.content.strip().upper()
    print(f"  [check] {verdict or '(empty)'}")
    return {"done": verdict.startswith("DONE")}


def answer(state: State) -> dict:
    """Write the final reply from the results only, so it can't invent numbers."""
    reply = llm.invoke([
        SystemMessage(content="Answer in one or two short sentences. Use only the results. "
                              "If a result is missing, say so."),
        HumanMessage(content=f"Question: {state['question']}\nResults:\n" + "\n".join(state["results"])),
    ])
    return {"answer": reply.content}


# ---------- 4. The graph: nodes plus edges. check can loop back to act. ----------
def route_after_check(state: State) -> str:
    return "answer" if state["done"] else "act"

graph = StateGraph(State)
graph.add_node("plan", plan)
graph.add_node("act", act)
graph.add_node("check", check)
graph.add_node("answer", answer)
graph.add_edge(START, "plan")
graph.add_edge("plan", "act")
graph.add_edge("act", "check")
graph.add_conditional_edges("check", route_after_check, {"act": "act", "answer": "answer"})
graph.add_edge("answer", END)
app = graph.compile()


def ask(question: str) -> str:
    state = app.invoke({"question": question, "plan": [], "next_step": 0, "results": [],
                        "steps_used": 0, "done": False, "answer": ""})
    print("  plan:")
    for i, step in enumerate(state["plan"], 1):
        print(f"    {i}. {step}")
    return state["answer"]


if __name__ == "__main__":
    if len(sys.argv) > 1:                              # one-shot: uv run 08-planning/echo.py "question"
        print("Echo:", ask(" ".join(sys.argv[1:])))
    else:
        print(f"Echo plans its own steps (max {MAX_STEPS}). Type 'quit' to stop.")
        while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
            print("Echo:", ask(q))
