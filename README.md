# Build with Me

Learn to build AI products by growing one assistant, **Echo**, one concept at a time.
Every episode is a runnable folder and uses a different framework, so you meet the whole landscape.

| # | Echo gains | Framework |
|---|---|---|
| 00 | Your setup, for free | Credits and subscriptions guide ([00-setup](00-setup/README.md)) |
| 01 | A chatbot in about 30 lines | Raw OpenAI-compatible SDK |
| 02 | A personality and rules | LangChain prompt templates |
| 03 | Memory that survives a restart | LangChain + SQLite |
| 04+ | Tools, RAG, voice, vision, planning, MCP, multi agent, evals, deploy | coming twice a week |

## Run any episode
```bash
git clone https://github.com/mrigankad/build-with-me && cd build-with-me
cp .env.example .env        # then fill in ONE provider
uv sync                     # or: pip install -e .
uv run 01-chatbot/chat.py
```
Works with Gemini, OpenAI, Claude, Ollama Cloud, or any OpenAI-compatible endpoint. No GPU needed.
