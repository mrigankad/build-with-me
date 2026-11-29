# Day 27 · Echo browses the web
**Framework:** Playwright (headless Chromium) driven by the model, a plain observe, decide, act loop

Give Echo a task and a website. It opens pages, follows links, reads what is on the screen and comes back with an answer and the source URL.

**You'll learn:** the browser agent loop (look at the page, the model picks one action as JSON, your code runs it), why you cap the steps, and how to keep the page text small enough for the model.

```bash
uv run --with playwright playwright install chromium     # once, downloads the browser
uv run 26-browser/echo_browser.py "Find the latest Python version on python.org"
uv run 26-browser/echo_browser.py "Go to python.org and find the Downloads page. Tell me what the page says about the latest version."
```

The browser runs headless, with no window. Change `headless=True` to `False` in `run()` to watch Echo click.

**Try this:** add a `{"action": "type", "text": "...", "into": "search"}` action that fills in a search box, then ask Echo to search python.org for "asyncio".
