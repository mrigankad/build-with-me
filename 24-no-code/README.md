# Day 25 · No code at all
**Framework:** n8n (open source workflow automation, runs on your machine)

The same Echo assistant, built by connecting four boxes instead of writing code: a chat trigger, an AI agent, a chat model and one tool.

**You'll learn:** how the agent ideas from this month map to a visual tool that non-coders on your team can edit.

## Run it

You need Node.js 20 or newer.

```bash
npx n8n
# first start downloads n8n, which can take several minutes
# then open http://localhost:5678 and create the local owner account
```

1. In n8n, go to **Workflows > Import from file** and pick `24-no-code/echo-workflow.json`.
2. Open the **OpenAI-compatible model** box and create a credential:
   - **API Key:** your key (for Ollama, any text works)
   - **Base URL:** the same `BASE_URL` as your `.env`, for example `https://generativelanguage.googleapis.com/v1beta/openai/` or `http://localhost:11434/v1`
3. In the same box, set the **model** to the same `MODEL` as your `.env`.
4. Click **Open chat** at the bottom and ask: `What time is it?`

The agent should call the `get_time` tool and answer with the current time.

## The four boxes

| Box | What it does | Which day taught it |
|---|---|---|
| When chat message received | Starts the workflow with your message | Day 2 |
| Echo agent | Runs the tool loop | Day 5 |
| OpenAI-compatible model | Any provider, one setting | Day 1 |
| get_time tool | A small JavaScript code step | Day 5 |

**Try this:** add a second tool box (for example a Calculator node) and ask a question that needs both tools.

**Note:** node versions change between n8n releases. If the import shows a box in red, delete it and add the same node again from the panel; the settings above still apply.

**Tested:** the workflow file imports cleanly with `n8n import:workflow` and keeps all four connected boxes. The live chat needs your own model credentials, so add them in step 2 before you try it.
