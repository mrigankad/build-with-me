# Day 17 · Search over a bigger library
**Framework:** Haystack

Echo searches a library of documents with BM25 keyword search, then answers using only the best matches and tells you which files it used.

**You'll learn:** document stores, a retriever, a prompt builder, a generator, wiring them into a pipeline, and showing sources. BM25 needs no embedding model, so nothing is downloaded.

```bash
uv run 16-search/echo.py "How do I get a refund after 10 days?"
uv run 16-search/echo.py          # interactive, 'quit' to stop
```
The sample library lives in `16-search/docs/` (seven short fictional documents). Drop your own `.md` or `.txt` files there and ask about them.

**Try this:** ask "What is the capital of France?" and check that Echo says it cannot find it. Then add a document that answers it and ask again.
