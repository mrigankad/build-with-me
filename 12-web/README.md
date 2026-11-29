# Day 13 · Echo on the web
**Framework:** FastAPI + plain fetch streaming (Server-Sent Events)

Echo gets a chat page in your browser, and its answers appear word by word as the model writes them.

**You'll learn:** streaming responses from the model, Server-Sent Events, reading a stream in the browser with `fetch`, and why the server should never trust a `system` message from the client.

```bash
uv run 12-web/server.py
# open http://localhost:8000
```
**Try this:** ask for a long answer, like "explain DNS in ten steps", and watch it stream. Then change `SYSTEM` in `server.py` to make Echo answer like a pirate, and restart the server.
