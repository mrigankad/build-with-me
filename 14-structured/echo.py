# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pydantic-ai-slim[openai]>=1.0",
#   "python-dotenv>=1.0",
# ]
# ///
"""Build with Me 15: Echo gives clean, structured answers.

Echo reads messy text (a chat message, an email) and returns a typed Order object.
Pydantic checks the shape. Our own validator checks the maths. When either fails,
the model gets the error message and tries again.
Run: uv run 14-structured/echo.py                       (three sample messages)
     uv run 14-structured/echo.py "hi, need 3 mugs at 250 each, total 750, ram"
"""
import os, sys
from datetime import date
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")   # hide the startup banner so the output is just JSON

# Pydantic AI speaks the OpenAI protocol, so the same .env settings work here too.
model = OpenAIChatModel(os.getenv("MODEL"), provider=OpenAIProvider(
    base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY")))


# ---------- 1. The shape we want back: a typed class, not a free-text reply ----------
class OrderItem(BaseModel):
    name: str
    quantity: int = Field(ge=1, description="whole number of units")
    unit_price: float = Field(ge=0, description="price for one unit, no currency symbol")


class Order(BaseModel):
    customer: Optional[str] = Field(default=None, description="name of the person or company, or null if not given")
    items: list[OrderItem] = Field(min_length=1)
    total: float = Field(description="the total amount stated or implied, no currency symbol")
    currency: Optional[str] = Field(default=None, description="three letter code such as INR or USD, only if the message names one, else null")
    delivery_date: Optional[date] = Field(default=None, description="YYYY-MM-DD, or null if not given")

    @field_validator("customer", "currency", mode="before")
    @classmethod
    def fake_nulls_become_none(cls, value):
        # Models sometimes write the word "null" or an empty string instead of a real null.
        if isinstance(value, str) and value.strip().lower() in {"", "null", "none", "unknown"}:
            return None
        return value


# ---------- 2. The agent: model + output type + instructions ----------
agent = Agent(
    model,
    output_type=Order,
    retries=3,                       # how many times the model may try again after a bad answer
    instructions=("Extract the order from the user's message. Messages can be messy, informal "
                  "or have typos. Use only facts in the message. Never invent a delivery date. "
                  f"Today is {date.today().isoformat()}."),
)


# ---------- 3. Our own rule: Pydantic checks types, we check the business logic ----------
@agent.output_validator
def totals_must_add_up(ctx: RunContext[None], order: Order) -> Order:
    # Why: the model may invent a total that does not match the items. We reject it and
    # send the reason back, so the model corrects itself on the next attempt.
    summed = sum(i.quantity * i.unit_price for i in order.items)
    if abs(summed - order.total) > 0.01:
        raise ModelRetry(f"The items add up to {summed:.2f}, but total is {order.total:.2f}. "
                         "Fix the total so it matches the items.")
    return order


SAMPLES = [
    "hey its priya from Kestrel Labs. pls send 3 standing desks at 18500 each and 2 chairs @ 7200. "
    "need them by 14 Dec 2026. total should be 69900",
    "Order for Ravi: 10 notebooks 45 each, 2 pens 12 each. no date. total 474",
    "2 mugs at 250 each and 1 tray at 250, total 9999 (typo, I meant 750)",
    "ok so we want 4 units of the blue kettle at 999.5 and 1 extra filter pack 150, "
    "can u deliver by 2026-12-20. amount is 4000 I think",
]


def extract(text: str) -> None:
    result = agent.run_sync(text)
    order: Order = result.output
    print(order.model_dump_json(indent=2))
    # Every model call is one request. Anything above 1 means the validator sent the model back.
    print(f"(model calls: {result.usage().requests}, retries: {result.usage().requests - 1})")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        extract(" ".join(sys.argv[1:]))
    else:
        for i, text in enumerate(SAMPLES, 1):
            print(f"\n--- message {i} ---\n{text}\n")
            extract(text)
