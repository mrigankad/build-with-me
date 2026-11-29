# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "dspy>=3.0",
#   "python-dotenv>=1.0",
# ]
# ///
"""Build with Me 16: Echo's prompts improve themselves (DSPy).

You don't write the prompt. You write a signature (inputs and outputs), a metric
(how to score an answer) and a few labelled examples. DSPy searches for the few-shot
examples that make the score go up, then keeps the best version.
Run: uv run 15-dspy/echo.py
"""
import os, sys
from typing import Literal
from dotenv import load_dotenv
import dspy

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")

# DSPy uses LiteLLM-style names: "openai/<model>" means "any OpenAI-compatible server".
lm = dspy.LM("openai/" + os.getenv("MODEL"), api_base=os.getenv("BASE_URL"),
             api_key=os.getenv("API_KEY"), max_tokens=1500, temperature=0)
dspy.configure(lm=lm)


# ---------- 1. A signature: what goes in, what comes out. No prompt text to write. ----------
class Triage(dspy.Signature):
    """Route a customer message to one support queue."""
    message: str = dspy.InputField()
    queue: Literal["finance", "security", "product", "sales"] = dspy.OutputField()


class Echo(dspy.Module):
    def __init__(self):
        super().__init__()
        self.classify = dspy.Predict(Triage)     # Predict = one LLM call, no reasoning step

    def forward(self, message: str):
        return self.classify(message=message)


# ---------- 2. A tiny labelled set. Train teaches the optimizer, dev measures honestly. ----------
# Our house rules (the model cannot know them): anything about invoices, payments or refunds
# goes to finance, even when it reads like a bug. Anything about logins, passwords or access
# goes to security, even when it reads like a bug. The optimizer must learn these from examples.
DATA = [
    ("The invoice page crashes when I open it.", "finance"),
    ("I can't log in, the two-factor code is rejected.", "security"),
    ("Can you add a Gantt chart view to projects?", "product"),
    ("How much does the team plan cost for 20 seats?", "sales"),
    ("My card was declined on renewal, please retry the payment.", "finance"),
    ("Someone else seems to have access to my workspace.", "security"),
    ("The board view drops cards when I drag them fast.", "product"),
    ("Do you offer a discount for nonprofits before I buy?", "sales"),
    ("The refund button on the receipts page does nothing.", "finance"),
    ("Password reset emails arrive after 40 minutes.", "security"),
    ("Export to Excel adds an extra blank row.", "product"),
    ("Can I book a demo for our procurement team next week?", "sales"),
    ("Tax invoice PDF has the wrong company name.", "finance"),
    ("Our SSO login loops back to the sign-in page.", "security"),
]
examples = [dspy.Example(message=m, queue=q).with_inputs("message") for m, q in DATA]
train, dev = examples[:8], examples[8:]


# ---------- 3. A metric: how we score one answer ----------
def metric(example, prediction, trace=None) -> bool:
    return prediction.queue == example.queue


# ---------- 4. Measure before, optimise, measure after ----------
evaluate = dspy.Evaluate(devset=dev, metric=metric, num_threads=1, display_progress=False)

def show_misses(program, label):
    # Which dev messages does the program still get wrong? Accuracy alone hides this.
    for ex in dev:
        got = program(message=ex.message).queue
        if got != ex.queue:
            print(f"  {label} missed: '{ex.message}' expected {ex.queue}, got {got}")


baseline = Echo()
before = evaluate(baseline).score
show_misses(baseline, "before")

# BootstrapFewShot runs the model on the training set, keeps the answers the metric
# accepts, and turns them into few-shot demonstrations inside the prompt.
optimizer = dspy.teleprompt.BootstrapFewShot(metric=metric, max_bootstrapped_demos=4, max_labeled_demos=8)
improved = optimizer.compile(Echo(), trainset=train)
after = evaluate(improved).score
show_misses(improved, "after")

print(f"\nDev accuracy before: {before:.1f}%   after: {after:.1f}%   ({len(dev)} unseen examples)")

print("\nDemonstrations the optimizer chose for the prompt:")
for demo in improved.classify.demos:
    print(f"  '{demo.message}' -> {demo.queue}")


if __name__ == "__main__":
    if len(sys.argv) > 1:                        # classify your own message with the improved prompt
        result = improved(message=" ".join(sys.argv[1:]))
        print(f"\nEcho says: {result.queue}")
