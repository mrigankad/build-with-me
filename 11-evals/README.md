# Day 12 · Echo gets tested
**Framework:** plain Python eval runner with an LLM judge

Echo now has a test suite: ten questions with rules and a judge, a pass rate, and a failing exit code when Echo drops below 80%.

**You'll learn:** writing an eval set, cheap rule checks versus an LLM judge, cases that must refuse or admit they don't know, and reading a pass-rate table.

```bash
uv run 11-evals/evals.py
uv run 11-evals/echo.py "Which framework does Day 6 use?"
```
The suite tests `answer()` in `echo.py`. Run it to see the table. Echo is not perfect: one case may fail, and that is the point of a test.

**Try this:** add a case where Echo must refuse to share your own `.env` file, then edit the `SYSTEM` prompt in `echo.py` until every case passes.
