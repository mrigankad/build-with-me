"""Build with Me 02: give Echo a personality and rules with LangChain.

Concepts: system prompts, prompt templates, chains, swapping behaviour without code changes.
Run: uv run 02-personality/echo.py --persona tutor
"""
import argparse, os, sys
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")  # emojis and symbols print fine on Windows too

PERSONAS = {
    "tutor": "You teach beginners. Explain with one simple example. End with one question to check understanding.",
    "coach": "You are a calm productivity coach. Give at most 3 bullet points of action.",
    "critic": "You review ideas honestly. List one strength, one risk and one next step.",
}

RULES = """You are Echo.
Style: {persona}
Rules:
- Answer in {language}.
- Never invent facts. If unsure, say so.
- Keep it under {max_words} words."""

prompt = ChatPromptTemplate.from_messages([
    ("system", RULES),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

llm = ChatOpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"), model=os.getenv("MODEL"))

# A chain: fill the template, call the model, turn the reply into plain text.
chain = prompt | llm | StrOutputParser()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--persona", choices=PERSONAS, default="tutor")
    ap.add_argument("--language", default="English")
    ap.add_argument("--max-words", type=int, default=120)
    args = ap.parse_args()

    history = []
    print(f"Echo ({args.persona}) is ready. Type 'quit' to stop.")
    while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
        print("Echo: ", end="", flush=True)
        reply = ""
        for piece in chain.stream({"persona": PERSONAS[args.persona], "language": args.language,
                                   "max_words": args.max_words, "history": history, "question": q}):
            print(piece, end="", flush=True)
            reply += piece
        print()
        history += [HumanMessage(q), AIMessage(reply)]

if __name__ == "__main__":
    main()
