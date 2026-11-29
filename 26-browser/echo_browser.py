# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "playwright>=1.47",
#   "openai>=1.50",
#   "python-dotenv>=1.0",
# ]
# ///
"""Build with Me 26: Echo browses the web. Playwright + the model.

Concepts: an observe-decide-act loop. Echo looks at the page (text and links),
the model picks one action as JSON, our code performs it, and the new page goes
back to the model. The loop stops when the model says done or we hit the step limit.
Setup once: uv run --with playwright playwright install chromium
Run:        uv run 26-browser/echo_browser.py "Find the latest Python version on python.org"
"""
import json, os, re, sys
from dotenv import load_dotenv
from openai import OpenAI
from playwright.sync_api import sync_playwright

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")
MAX_STEPS = 8   # a safety limit: a confused model must not browse forever

SYSTEM = (
    "You control a web browser to answer the user's task. Each turn you see the current "
    "page (URL, title, text, links) and reply with ONE JSON object and nothing else:\n"
    '{"action": "goto", "url": "https://..."}\n'
    '{"action": "click", "text": "exact link text from the list"}\n'
    '{"action": "done", "answer": "the answer, with the source URL"}\n'
    "Use only links that appear in the page you were shown. Never invent a URL."
)


def observe(page) -> str:
    """Turn the page into plain text the model can read. Cheap and small on purpose."""
    text = page.inner_text("body")[:3000]
    links = page.eval_on_selector_all(
        "a[href]", "els => els.map(e => [e.innerText.trim(), e.href]).filter(x => x[0]).slice(0, 40)")
    link_lines = "\n".join(f"- {t[:60]} ({h})" for t, h in links)
    return f"URL: {page.url}\nTITLE: {page.title()}\nTEXT:\n{text}\nLINKS:\n{link_lines}"


def decide(task: str, observation: str, history: list) -> dict:
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"TASK: {task}"}] + history[-6:] + \
               [{"role": "user", "content": observation}]
    reply = client.chat.completions.create(model=MODEL, messages=messages, temperature=0, max_tokens=1000)
    msg = reply.choices[0].message
    # Some models answer with a "tool call" holding our JSON instead of text. Read the
    # arguments in that case, so the loop works with any provider.
    raw = msg.content or (msg.tool_calls[0].function.arguments if msg.tool_calls else "")
    match = re.search(r"\{.*\}", raw, re.S)           # models sometimes add words around the JSON
    try:
        return json.loads(match.group(0))
    except (AttributeError, json.JSONDecodeError):
        return {"action": "done", "answer": f"Could not read the model's action: {raw[:120]}"}


def run(task: str) -> str:
    history = []
    with sync_playwright() as p:
        # headless=True: no window opens. Set it to False to watch Echo click around.
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            for step in range(1, MAX_STEPS + 1):
                action = decide(task, observe(page), history)   # the model picks even the first URL
                print(f"  [step {step}] {action}")
                history.append({"role": "assistant", "content": json.dumps(action)})
                if action.get("action") == "done":
                    return action.get("answer", "")
                if action.get("action") == "goto":
                    page.goto(action["url"], timeout=20000, wait_until="domcontentloaded")
                elif action.get("action") == "click":
                    page.get_by_role("link", name=action["text"], exact=True).first.click(timeout=10000)
                    page.wait_for_load_state("domcontentloaded")
                # Keep history short: the newest page is already sent as the latest message.
                history.append({"role": "user", "content": "Action done. The current page follows."})
            return "Stopped after the step limit without an answer."
        finally:
            browser.close()


if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) or "Find the latest Python version on python.org"
    print("Echo:", run(task))
