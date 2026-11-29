# Day 23 · Echo joins the office
**Framework:** Microsoft Semantic Kernel (Python, `semantic-kernel` 1.36) with the OpenAI connector

Echo drafts emails, summarises meeting notes into owned actions, and works out the next working day, all through a plugin the kernel calls for it.

**You'll learn:** plugins and `@kernel_function`, automatic function calling (`FunctionChoiceBehavior.Auto`), filters to log every call, and why a date question should go to plain Python rather than the model.

```bash
uv run 22-office/office.py "Draft an email: the deck is ready, review by Monday."
uv run 22-office/office.py          # chat mode, type 'quit' to stop
```

Semantic Kernel 1.36 to 1.40 pins pydantic below 2.12, so the script asks for Python 3.11 to 3.13. uv picks an installed 3.11 to 3.13 interpreter on its own.

**Try this:** add a `@kernel_function` called `word_count(text: str)` to `OfficePlugin`, then ask Echo "How many words is this paragraph?". Watch the `[tool]` line appear.
