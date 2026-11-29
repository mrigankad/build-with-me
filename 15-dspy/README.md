# Day 16 · Prompts that improve themselves
**Framework:** DSPy

Echo's routing prompt is never written by hand. DSPy tries examples from a small labelled set, keeps the ones that score well, and builds the prompt from them, so accuracy goes up on messages it has not seen.

**You'll learn:** signatures instead of prompt text, a metric, a train and dev split, the BootstrapFewShot optimizer, and how to measure before and after.

```bash
uv run 15-dspy/echo.py                                    # before/after accuracy, then the demos it chose
uv run 15-dspy/echo.py "Why was I charged for a seat I removed?"
```
The labels follow house rules the model cannot know: invoice and refund problems go to finance even when they look like bugs. The dev set is only six messages, so treat the numbers as a demo, not a benchmark.

**Try this:** add two labelled messages to `DATA` that break a house rule, rerun, and see whether the optimizer picks them as demonstrations.
