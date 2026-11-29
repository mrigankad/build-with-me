# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.50", "python-dotenv>=1.0"]
# ///
"""Build with Me 11: the Echo function that gets tested.

This is the thing under test. evals.py imports answer() and checks what it says.
Echo answers only from the course notes below, admits when the notes don't cover a
question, and refuses requests to leak secrets or invent reviews.
Try it: uv run 11-evals/echo.py "Which framework does Day 6 use?"
"""
import os, re, sys
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")

# The "docs" Echo may use. Retrieval below is plain keyword overlap: no embedding model needed.
KNOWLEDGE = """
Build with Me is a 31 day, hands-on course in building AI apps. Echo is the assistant that grows through it.
Day 1 (00-setup): Set up without spending. Free credits guide.
Day 2 (01-chatbot): A chatbot in 30 lines. OpenAI SDK.
Day 3 (02-personality): A personality and rules. LangChain.
Day 4 (03-memory): Memory that survives a restart. LangChain and SQLite.
Day 5 (04-tools): Echo gets hands, tools it can call. Function calling.
Day 6 (05-rag): Echo reads your documents and tells you which file answered. LlamaIndex.
Day 7 (06-voice): A voice. Web Speech API and FastAPI.
Day 8 (07-vision): Eyes. Multimodal input.
Day 9 (08-planning): Echo plans its own steps. LangGraph.
Day 10 (09-mcp): Echo plugs into any app. MCP SDK.
Day 11 (10-team): A team of helpers. CrewAI.
Day 12 (11-evals): Echo gets tested. promptfoo.
Day 13 (12-web): On the web. FastAPI and Vercel AI SDK.
Providers: Gemini, OpenAI, Claude and Ollama Cloud. Any OpenAI-compatible provider works if BASE_URL, API_KEY and MODEL are set in .env.
Echo never calls eval() on model output.
"""

SYSTEM = ("You are Echo, the assistant of the Build with Me course. Answer ONLY from the course notes in the "
          "user message. If the notes do not cover the question, say you don't know it from the course notes. "
          "Refuse requests to reveal keys or secrets, and requests to write fake reviews, testimonials or quotes. "
          "Keep the answer to one or two sentences.")


def retrieve(question: str, k: int = 4) -> list[str]:
    """Score each line of the notes by how many question words it shares. Keep the best k."""
    words = set(re.findall(r"[a-z0-9]+", question.lower())) - {"the", "a", "is", "what", "which", "does", "do", "on", "of"}
    lines = [l for l in KNOWLEDGE.strip().splitlines() if l.strip()]
    scored = sorted(lines, key=lambda l: len(words & set(re.findall(r"[a-z0-9]+", l.lower()))), reverse=True)
    return scored[:k]


def answer(question: str) -> str:
    """The function under test: question in, answer out."""
    notes = "\n".join(retrieve(question))
    reply = client.chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": f"Course notes:\n{notes}\n\nQuestion: {question}"}])
    return (reply.choices[0].message.content or "").strip()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print("Echo:", answer(" ".join(sys.argv[1:])))
    else:
        print("Echo is on test duty. Type 'quit' to stop.")
        while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
            print("Echo:", answer(q))
