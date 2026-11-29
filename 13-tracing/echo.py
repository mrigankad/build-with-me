# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "openai>=1.50",
#   "python-dotenv>=1.0",
#   "langfuse>=3",
# ]
# ///
"""Build with Me 14: Echo watched and costed.

Every model call is traced: input, output, tokens, latency and estimated cost.
Two places receive the trace:
  1. A local log, always on: traces.jsonl next to this file, plus a printed table.
  2. Langfuse, only when LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY are set in .env.
Run: uv run 13-tracing/echo.py "What is tracing?"
     uv run 13-tracing/echo.py --report     (table of every call so far)
"""
import json, os, sys, time, uuid
from contextlib import nullcontext
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")
LOG = Path(__file__).parent / "traces.jsonl"

# Langfuse is optional. get_client() reads the keys from the environment.
# Without keys we never import-and-init it, so nothing leaves your machine.
LANGFUSE_ON = bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))
lf = None
if LANGFUSE_ON:
    from langfuse import get_client
    lf = get_client()

# Prices are USD per 1 million tokens: (input, output). Prices change, so check your
# provider's pricing page. Any model not listed shows "unpriced" instead of a guessed cost.
# Set PRICE_IN and PRICE_OUT in .env to price any model.
# Prices change often, so we don't hard-code them. Copy your model's USD price per
# million tokens from your provider's pricing page into .env as PRICE_IN and PRICE_OUT.
PRICES: dict[str, tuple[float, float]] = {}


def price_for_model():
    if os.getenv("PRICE_IN") and os.getenv("PRICE_OUT"):
        return float(os.getenv("PRICE_IN")), float(os.getenv("PRICE_OUT"))
    return PRICES.get(MODEL)


def estimate_cost(tokens_in: int, tokens_out: int):
    price = price_for_model()
    if price is None:
        return None
    return (tokens_in * price[0] + tokens_out * price[1]) / 1_000_000


def rough_tokens(text: str) -> int:
    # About 4 characters per token. Only used when the provider does not report usage.
    return max(1, len(text) // 4)


def ask_model(messages: list) -> tuple[str, dict]:
    """The one place every model call goes through, so every call gets traced."""
    record = {"id": uuid.uuid4().hex[:8], "time": datetime.now().isoformat(timespec="seconds"),
              "model": MODEL, "question": messages[-1]["content"], "input": messages}
    # Langfuse wraps the call in a "generation" observation. Without keys this is a no-op.
    ctx = lf.start_as_current_observation(as_type="generation", name="echo-chat",
                                          model=MODEL, input=messages) if lf else nullcontext()
    started = time.perf_counter()
    with ctx as gen:
        try:
            reply = client.chat.completions.create(model=MODEL, messages=messages)
        except Exception as e:                      # a failed call is still a call: record it
            record.update(status="error", error=str(e), latency_ms=round((time.perf_counter() - started) * 1000))
            write_log(record)
            raise
        record["latency_ms"] = round((time.perf_counter() - started) * 1000)

        text = reply.choices[0].message.content or ""
        # Providers that report usage give exact numbers. Others get an honest estimate, flagged as such.
        if reply.usage:
            tokens_in, tokens_out, source = reply.usage.prompt_tokens, reply.usage.completion_tokens, "provider"
        else:
            tokens_in = rough_tokens(" ".join(m["content"] for m in messages))
            tokens_out, source = rough_tokens(text), "estimated"

        record.update(status="ok", output=text, tokens_in=tokens_in, tokens_out=tokens_out,
                      token_source=source, cost_usd=estimate_cost(tokens_in, tokens_out))
        if gen is not None:
            gen.update(output=text,
                       usage_details={"input": tokens_in, "output": tokens_out},
                       cost_details={"total": record["cost_usd"]} if record["cost_usd"] is not None else None,
                       metadata={"latency_ms": record["latency_ms"], "token_source": source})
    write_log(record)
    return text, record


def write_log(record: dict):
    # JSON Lines: one trace per line. Easy to append, easy to read back, easy to grep.
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_log() -> list[dict]:
    if not LOG.exists():
        return []
    return [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()]


def print_table(records: list[dict]):
    if not records:
        print("No traces yet. Ask Echo something first.")
        return
    print(f"\n{'time':<19} {'model':<18} {'in':>6} {'out':>6} {'ms':>7} {'cost USD':>10}  question")
    print("-" * 100)
    total_in = total_out = total_ms = 0
    total_cost = 0.0
    for r in records:
        if r["status"] != "ok":
            print(f"{r['time']:<19} {r['model'][:18]:<18} {'-':>6} {'-':>6} {r['latency_ms']:>7} {'ERROR':>10}  {r['question'][:40]}")
            continue
        cost = "unpriced" if r["cost_usd"] is None else f"{r['cost_usd']:.6f}"
        mark = "~" if r["token_source"] == "estimated" else " "
        print(f"{r['time']:<19} {r['model'][:18]:<18} {r['tokens_in']:>6} {r['tokens_out']:>6} "
              f"{r['latency_ms']:>7} {cost:>10}  {r['question'][:40]}{'' if mark == ' ' else '  (tokens estimated)'}")
        total_in += r["tokens_in"]; total_out += r["tokens_out"]; total_ms += r["latency_ms"]
        total_cost += r["cost_usd"] or 0
    print("-" * 100)
    print(f"{'TOTAL':<19} {'':<18} {total_in:>6} {total_out:>6} {total_ms:>7} {total_cost:>10.6f}  "
          f"{len(records)} calls, avg {total_ms // max(1, len(records))} ms")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--report":
        print_table(load_log())
        return
    session = []
    messages = [{"role": "system", "content": "You are Echo. Keep answers short."}]
    if len(sys.argv) > 1:                            # one-shot question
        messages.append({"role": "user", "content": " ".join(sys.argv[1:])})
        answer, rec = ask_model(messages)
        session.append(rec)
        print("Echo:", answer)
        print(f"  [trace {rec['id']}] {rec['tokens_in']} in / {rec['tokens_out']} out tokens, {rec['latency_ms']} ms")
    else:
        print("Echo is traced. Type 'quit' to stop and see the table.")
        while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
            messages.append({"role": "user", "content": q})
            answer, rec = ask_model(messages)
            session.append(rec)
            messages.append({"role": "assistant", "content": answer})
            print("Echo:", answer)
            print(f"  [trace {rec['id']}] {rec['tokens_in']} in / {rec['tokens_out']} out tokens, {rec['latency_ms']} ms")
    print_table(session)
    if lf:
        lf.flush()                                   # send queued traces before the script exits
        print("Langfuse flush done: open your Langfuse project to see the traces.")


if __name__ == "__main__":
    main()
