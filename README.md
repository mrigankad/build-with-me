<p align="center"><img src="assets/banner.png" alt="Build with Me: build AI apps, one day at a time" width="100%"></p>

<p align="center">
  <a href="https://github.com/mrigankad/build-with-me/actions/workflows/check.yml"><img src="https://github.com/mrigankad/build-with-me/actions/workflows/check.yml/badge.svg" alt="checks"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-FF5A1F" alt="python 3.11+">
  <img src="https://img.shields.io/badge/providers-Gemini%20%7C%20OpenAI%20%7C%20Claude%20%7C%20Ollama-121212" alt="providers">
  <img src="https://img.shields.io/badge/license-MIT-FFB08A" alt="MIT">
</p>

**Build with Me** is a 31 day, hands-on course in building AI apps. You grow one assistant, **Echo**, from a 30 line chatbot into an agent that talks, sees, plans, uses tools and ships to the web. Every day uses a different framework, so by the end you know the whole landscape, not just one library.

- Every episode is a folder you can run on its own.
- Every episode works with **any OpenAI-compatible provider**. Change one line in `.env`.
- You don't need a GPU, and you can start for free (see [Day 1](00-setup/README.md)).

## Quick start

```bash
git clone https://github.com/mrigankad/build-with-me
cd build-with-me
cp .env.example .env        # fill in ONE provider (Gemini's free tier works)
uv sync                     # or: pip install -e .
uv run 01-chatbot/chat.py
```

## The 31 days

| Day | Date | Folder | Echo learns | Framework | Status |
|---|---|---|---|---|---|
| 1 | Dec 1 | [00-setup](00-setup) | Set up without spending | Free credits guide | ✅ |
| 2 | Dec 2 | [01-chatbot](01-chatbot) | A chatbot in 30 lines | OpenAI SDK | ✅ |
| 3 | Dec 3 | [02-personality](02-personality) | A personality and rules | LangChain | ✅ |
| 4 | Dec 4 | [03-memory](03-memory) | Memory that survives a restart | LangChain + SQLite | ✅ |
| 5 | Dec 5 | [04-tools](04-tools) | Tools it can call | Function calling | ✅ |
| 6 | Dec 6 | [05-rag](05-rag) | Knows your documents | LlamaIndex | ✅ |
| 7 | Dec 7 | [06-voice](06-voice) | A voice | Web Speech API + FastAPI | ✅ |
| 8 | Dec 8 | [07-vision](07-vision) | Eyes | Multimodal input | ✅ |
| 9 | Dec 9 | [08-planning](08-planning) | Plans its own steps | LangGraph | ✅ |
| 10 | Dec 10 | [09-mcp](09-mcp) | Plugs into any app | MCP SDK | ✅ |
| 11 | Dec 11 | [10-team](10-team) | A team of helpers | CrewAI | ✅ |
| 12 | Dec 12 | [11-evals](11-evals) | Tested | Python eval runner + LLM judge | ✅ |
| 13 | Dec 13 | [12-web](12-web) | On the web | FastAPI streaming | ✅ |
| 14 | Dec 14 | [13-tracing](13-tracing) | Watched and costed | Langfuse | ✅ |
| 15 | Dec 15 | [14-structured](14-structured) | Clean structured answers | Pydantic AI | ✅ |
| 16 | Dec 16 | [15-dspy](15-dspy) | Prompts that improve themselves | DSPy | ✅ |
| 17 | Dec 17 | [16-search](16-search) | Search over a big library | Haystack | ✅ |
| 18 | Dec 18 | [17-code-agent](17-code-agent) | Writes and runs code | smolagents | ✅ |
| 19 | Dec 19 | [18-typescript](18-typescript) | Echo in TypeScript | Mastra | ✅ |
| 20 | Dec 20 | 19-handoffs | Hands off between agents | OpenAI Agents SDK | soon |
| 21 | Dec 21 | 20-adk | Google's agent kit | Google ADK | soon |
| 22 | Dec 22 | 21-debate | Agents that debate | AutoGen | soon |
| 23 | Dec 23 | [22-office](22-office) | Office helper | Semantic Kernel | ✅ |
| 24 | Dec 24 | [23-agno](23-agno) | Fast agent with memory and tools | Agno | ✅ |
| 25 | Dec 25 | [24-no-code](24-no-code) | No code version | n8n | ✅ |
| 26 | Dec 26 | [25-phone](25-phone) | Takes phone calls | LiveKit Agents or Pipecat | ✅ |
| 27 | Dec 27 | [26-browser](26-browser) | Browses the web | browser-use | ✅ |
| 28 | Dec 28 | [27-guardrails](27-guardrails) | Safe from prompt injection | Guardrails | ✅ |
| 29 | Dec 29 | [28-background](28-background) | Works while you sleep | Scheduled agent | ✅ |
| 30 | Dec 30 | [29-finetune](29-finetune) | Its own small model | Unsloth on free Colab | ✅ |
| 31 | Dec 31 | [30-recap](30-recap) | Echo v1: what you built | Recap | ✅ |

New episodes land daily at 10:00 AM IST. ⭐ Star the repo to get them.

## Providers

| Provider | `BASE_URL` | Cost to start |
|---|---|---|
| Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` | Free tier (prompts may be used to improve Google products) |
| OpenAI | `https://api.openai.com/v1` | Pay per token |
| Claude | `https://api.anthropic.com/v1/` | Pay per token |
| Ollama Cloud | `http://localhost:11434/v1` | Pay per token, runs remotely |

## Follow along

Daily posts with slides on [LinkedIn](https://www.linkedin.com/in/kamigorosh1/). Questions and ideas: open an [issue](https://github.com/mrigankad/build-with-me/issues).

## License

[MIT](LICENSE). Use the code in your own projects.
