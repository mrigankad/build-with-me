"""Build with Me 05: Echo reads your documents (RAG) with LlamaIndex.

Concepts: load, split into chunks, index, retrieve the relevant chunks, answer with sources.
This version finds chunks by keywords, so it needs no embedding model and runs anywhere.
Run: uv run 05-rag/echo.py "When do you open on Saturday?"
"""
import os, sys
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader, SimpleKeywordTableIndex, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.llms.openai_like import OpenAILike

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
DOCS = os.path.join(os.path.dirname(__file__), "docs")    # drop your own .md, .txt or .pdf files here

# 1. The model that writes the answer (any OpenAI-compatible provider).
Settings.llm = OpenAILike(model=os.getenv("MODEL"), api_base=os.getenv("BASE_URL"),
                          api_key=os.getenv("API_KEY"), is_chat_model=True, context_window=32000)

# 2. Load every file and split it into small chunks.
docs = SimpleDirectoryReader(DOCS).load_data()
for d in docs:                                      # index the words, not the file paths
    d.excluded_llm_metadata_keys = list(d.metadata)
chunks = SentenceSplitter(chunk_size=120, chunk_overlap=20).get_nodes_from_documents(docs)

# 3. Index the chunks by keyword. (Day 16 upgrades this to meaning-based search.)
index = SimpleKeywordTableIndex(chunks, max_keywords_per_chunk=60)

# 4. A query engine: retrieve the best chunks, then answer using only them.
engine = index.as_query_engine(retriever_mode="simple", num_chunks_per_query=3)


def ask(question: str) -> str:
    response = engine.query(question)
    if not response.source_nodes:                   # nothing relevant: say so, don't guess
        return "I couldn't find that in your documents."
    sources = sorted({n.metadata.get("file_name", "?") for n in response.source_nodes})
    return f"{response}\n   sources: {', '.join(sources) or 'none found'}"


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print("Echo:", ask(" ".join(sys.argv[1:])))
    else:
        print(f"Echo has read {len(docs)} files ({len(chunks)} chunks). Ask away, 'quit' to stop.")
        while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
            print("Echo:", ask(q))
