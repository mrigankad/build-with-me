# Day 15 · Clean structured answers
**Framework:** Pydantic AI

Echo reads a messy message (an order, typed in a hurry) and returns a typed order object that your code can trust, with a retry when the answer does not check out.

**You'll learn:** typed outputs with Pydantic models, field rules, a custom validator for business logic, and how the retry loop sends the error back to the model.

```bash
uv run 14-structured/echo.py                       # four sample messages
uv run 14-structured/echo.py "5 laptops at 1,20,000 each, total 6,00,000, for Meera"
```
The model returns JSON that matches `Order`. If the total does not equal the sum of the items, the validator rejects the answer and the model tries again.

**Try this:** change the `ModelRetry` message in `totals_must_add_up`, then send a message with a wrong total and watch the retry count change.
