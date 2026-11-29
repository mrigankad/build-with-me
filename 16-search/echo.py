# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "haystack-ai>=2.10",
#   "python-dotenv>=1.0",
# ]
# ///
"""Build with Me 17: Echo searches a bigger library (Haystack).

Haystack is a pipeline: components wired together. Here the pipeline is
  question -> BM25 search over the documents -> prompt with the best matches -> model answer
BM25 is keyword search with word-frequency scoring. It needs no embedding model, so it runs
anywhere and downloads nothing. Echo answers only from the documents and cites them.
Run: uv run 16-search/echo.py "How do I get a refund after 10 days?"
"""
import os, re, sys
from pathlib import Path
from dotenv import load_dotenv
from haystack import Document, Pipeline
from haystack.components.builders import ChatPromptBuilder
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever
from haystack.document_stores.in_memory import InMemoryDocumentStore
from haystack.utils import Secret

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
DOCS = Path(__file__).parent / "docs"        # drop your own .md or .txt files here

# 1. The document store: an in-memory list of documents. Good for thousands of short docs.
store = InMemoryDocumentStore()
store.write_documents([Document(content=p.read_text(encoding="utf-8"), meta={"file_name": p.name})
                       for p in sorted(DOCS.glob("*.md")) + sorted(DOCS.glob("*.txt"))])

# 2. The prompt: Jinja template. Numbered documents make citations possible.
TEMPLATE = """
{% message role="system" %}
You answer questions using only the numbered documents and state only facts found in them. Cite the numbers you used, in plain brackets like [1].
If the documents do not contain the answer, say you could not find it. Do not guess.
Keep it to a few sentences.

{% for doc in documents %}
[{{ loop.index }}] {{ doc.meta.file_name }}: {{ doc.content }}
{% endfor %}
{% endmessage %}
{% message role="user" %}{{ question }}{% endmessage %}
"""

# 3. Wire the pipeline. OpenAIChatGenerator talks to any OpenAI-compatible provider.
pipeline = Pipeline()
pipeline.add_component("retriever", InMemoryBM25Retriever(document_store=store, top_k=3))
pipeline.add_component("prompt", ChatPromptBuilder(template=TEMPLATE, required_variables=["question", "documents"]))
pipeline.add_component("llm", OpenAIChatGenerator(api_key=Secret.from_token(os.getenv("API_KEY")),
                                                  api_base_url=os.getenv("BASE_URL"), model=os.getenv("MODEL")))
pipeline.connect("retriever.documents", "prompt.documents")   # the best matches go into the prompt
pipeline.connect("prompt.prompt", "llm.messages")             # and the prompt goes to the model


def ask(question: str) -> str:
    try:
        result = pipeline.run({"retriever": {"query": question}, "prompt": {"question": question}},
                              include_outputs_from={"retriever"})  # keep the retrieved docs for the sources
    except Exception as e:                       # a provider hiccup (e.g. HTTP 502) should not crash the chat
        return f"Echo could not reach the model ({e.__class__.__name__}). Try again."
    answer = result["llm"]["replies"][0].text
    found = result["retriever"]["documents"]
    if not found:
        return "I could not find anything about that in the library."
    # BM25 always returns its top matches, even for "What is the capital of France?".
    # So we only list the documents the answer actually cites: [1], [2], ...
    # Some models write full-width brackets (like 【1】), so accept both styles.
    cited = sorted({int(n) for n in re.findall(r"[\[【](\d+)[\]】]", answer) if 1 <= int(n) <= len(found)})
    if not cited:
        return f"{answer}\n   sources: none, the answer did not use the documents"
    lines = [f"   [{n}] {found[n - 1].meta['file_name']} (score {found[n - 1].score:.2f})" for n in cited]
    return f"{answer}\n   sources:\n" + "\n".join(lines)


if __name__ == "__main__":
    print(f"Echo has indexed {store.count_documents()} documents. Ask away, 'quit' to stop.")
    if len(sys.argv) > 1:
        print("Echo:", ask(" ".join(sys.argv[1:])))
    else:
        while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
            print("Echo:", ask(q))
