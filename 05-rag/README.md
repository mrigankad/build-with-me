# Day 6 · Echo reads your documents (RAG)
**Framework:** LlamaIndex

Echo answers questions from your own files and tells you which file the answer came from. If the answer isn't in your files, it says so instead of guessing.

**You'll learn:** loading files, chunking, indexing, retrieval, answering with sources.

```bash
uv run 05-rag/echo.py "When do you open on Saturday?"
```
Put your own `.md`, `.txt` or `.pdf` files in `05-rag/docs/` and ask about them.

This version retrieves by keywords, so it needs no embedding model. Day 16 upgrades it to meaning-based search.
