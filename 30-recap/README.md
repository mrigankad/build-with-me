# Day 31 · Echo v1: what you built

**Framework:** plain Python, OpenAI-compatible SDK, SQLite, and the skills from Days 2 to 30

Echo v1 puts the month together in one 150 line app: it chats, remembers you, does maths, knows the time and answers from your documents.

**You'll learn:** how the pieces from earlier days fit into one program, and how to read the whole course as a map of the AI app stack.

```bash
uv run 30-recap/echo_v1.py                                  # chat, type /help for the skills
uv run 30-recap/echo_v1.py --ask "What are the opening hours on Saturday?"
uv run 30-recap/echo_v1.py --user riya --ask "What is 23*17+4, and what time is it?"
```

Echo v1 keeps its memory in `echo_v1.db` (SQLite, created on first run) and searches the `docs/` folder. Commands inside the chat: `/help`, `/forget`, `/quit`.

## The 31 days

Each folder runs on its own.

| Day | Date | Folder | Echo learns | Framework |
|---|---|---|---|---|
| 1 | Dec 1 | [00-setup](00-setup) | Set up without spending | Free credits guide |
| 2 | Dec 2 | [01-chatbot](01-chatbot) | A chatbot in 30 lines | OpenAI SDK |
| 3 | Dec 3 | [02-personality](02-personality) | A personality and rules | LangChain |
| 4 | Dec 4 | [03-memory](03-memory) | Memory that survives a restart | LangChain + SQLite |
| 5 | Dec 5 | [04-tools](04-tools) | Tools it can call | Function calling |
| 6 | Dec 6 | [05-rag](05-rag) | Knows your documents | LlamaIndex |
| 7 | Dec 7 | [06-voice](06-voice) | A voice | Web Speech API + FastAPI |
| 8 | Dec 8 | [07-vision](07-vision) | Eyes | Multimodal input |
| 9 | Dec 9 | [08-planning](08-planning) | Plans its own steps | LangGraph |
| 10 | Dec 10 | [09-mcp](09-mcp) | Plugs into any app | MCP SDK |
| 11 | Dec 11 | [10-team](10-team) | A team of helpers | CrewAI |
| 12 | Dec 12 | [11-evals](11-evals) | Tested | promptfoo |
| 13 | Dec 13 | [12-web](12-web) | On the web | FastAPI + Vercel AI SDK |
| 14 | Dec 14 | [13-tracing](13-tracing) | Watched and costed | Langfuse |
| 15 | Dec 15 | [14-structured](14-structured) | Clean structured answers | Pydantic AI |
| 16 | Dec 16 | [15-dspy](15-dspy) | Prompts that improve themselves | DSPy |
| 17 | Dec 17 | [16-search](16-search) | Search over a big library | Haystack |
| 18 | Dec 18 | [17-code-agent](17-code-agent) | Writes and runs code | smolagents |
| 19 | Dec 19 | [18-typescript](18-typescript) | Echo in TypeScript | Mastra |
| 20 | Dec 20 | [19-handoffs](19-handoffs) | Hands off between agents | OpenAI Agents SDK |
| 21 | Dec 21 | [20-adk](20-adk) | Google's agent kit | Google ADK |
| 22 | Dec 22 | [21-debate](21-debate) | Agents that debate | AutoGen |
| 23 | Dec 23 | [22-office](22-office) | Office helper | Semantic Kernel |
| 24 | Dec 24 | [23-agno](23-agno) | Fast agent with memory and tools | Agno |
| 25 | Dec 25 | [24-no-code](24-no-code) | No code version | n8n |
| 26 | Dec 26 | [25-phone](25-phone) | Takes phone calls | LiveKit Agents or Pipecat |
| 27 | Dec 27 | [26-browser](26-browser) | Browses the web | browser-use |
| 28 | Dec 28 | [27-guardrails](27-guardrails) | Safe from prompt injection | Guardrails |
| 29 | Dec 29 | [28-background](28-background) | Works while you sleep | Scheduled agent |
| 30 | Dec 30 | [29-finetune](29-finetune) | Its own small model | Unsloth on free Colab |
| 31 | Dec 31 | [30-recap](30-recap) | Echo v1: what you built | Recap |

**Try this:** add a `flip_coin()` tool to `echo_v1.py`, drop a new `.md` file into `docs/`, and ask Echo a question only that file can answer.
