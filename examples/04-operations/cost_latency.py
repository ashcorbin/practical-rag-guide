"""Cost and latency for the Practical RAG Guide (Part 4).

estimate: what 1,000 questions cost with different settings. Plain arithmetic, no API key.
cache:    an answer cache whose key covers everything that can change the answer.
measure:  times search, first word and full answer against a real model, and prices each call.

    pip install -r examples/requirements.txt
    python examples/04-operations/cost_latency.py estimate
    python examples/04-operations/cost_latency.py estimate --chunks 10 --answer 300
    python examples/04-operations/cost_latency.py cache
    export OPENAI_API_KEY=...
    python examples/04-operations/cost_latency.py measure --limit 5
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import time
from dataclasses import dataclass, field

# US dollars per million tokens, standard processing, read on 17 December 2026 from
# https://developers.openai.com/api/docs/pricing. Check them before you rely on a result.
PRICES = {
    "gpt-6-luna": {"input": 0.10, "cached": 0.01, "write": 0.125, "output": 0.50},
    "gpt-6.1-terra": {"input": 1.00, "cached": 0.05, "write": 1.25, "output": 5.00},
    "gpt-6.2-sol": {"input": 2.00, "cached": 0.10, "write": 2.50, "output": 10.00},
}
BATCH_DISCOUNT = 0.5
MIN_CACHEABLE = 1024  # shorter prefixes aren't cached by the provider


def price(model: str, plain: int, output: int, cached: int = 0, written: int = 0) -> float:
    """Dollars for one call. The three kinds of input tokens have three different prices."""
    p = PRICES[model]
    return (plain * p["input"] + cached * p["cached"] + written * p["write"] + output * p["output"]) / 1e6


def estimate(fixed: int, chunks: int, chunk: int, question: int, answer: int, hit_rate: float) -> None:
    """fixed: tokens that are the same in every prompt. Everything else changes per question."""
    changing = chunks * chunk + question
    total = fixed + changing
    base = price("gpt-6.2-sol", total, answer)
    rows = [("gpt-6.2-sol, no prompt caching", base)]
    if total >= MIN_CACHEABLE:
        rows.append(("  default caching, never reused", price("gpt-6.2-sol", 0, answer, written=total)))
    if fixed >= MIN_CACHEABLE:
        rows.append(("  fixed part read from cache", price("gpt-6.2-sol", changing, answer, cached=fixed)))
    if chunks > 5:
        few = fixed + 5 * chunk + question
        rows.append((f"  5 chunks instead of {chunks}", price("gpt-6.2-sol", few, answer)))
    rows += [
        ("  half as long an answer", price("gpt-6.2-sol", total, answer // 2)),
        (f"  answer cache, {hit_rate:.0%} hits", base * (1 - hit_rate)),
        ("  batch processing", base * BATCH_DISCOUNT),
        ("gpt-6.1-terra", price("gpt-6.1-terra", total, answer)),
        ("gpt-6-luna", price("gpt-6-luna", total, answer)),
    ]
    print(f"{total} input tokens ({fixed} fixed), {answer} output tokens\n")
    print(f"{'':<36}{'per 1,000':>11}{'compared':>10}")
    for name, cost in rows:
        print(f"{name:<36}{'$' + format(cost * 1000, '.2f'):>11}{cost / base - 1:>+10.0%}")
    output_share = answer * PRICES["gpt-6.2-sol"]["output"] / 1e6 / base
    print(f"\nIn the first row, the answer is {answer / (total + answer):.0%} of the tokens "
          f"and {output_share:.0%} of the cost.")


@dataclass
class AnswerCache:
    """Reuses answers to repeated questions. In production, use Redis or your database."""

    seconds: float = 24 * 3600
    entries: dict[str, tuple[float, str]] = field(default_factory=dict)

    @staticmethod
    def key(question: str, *, groups: set[str], index: str, prompt: str, model: str) -> str:
        """Everything that can change the answer belongs in the key."""
        normalized = " ".join(question.lower().split()).rstrip("?!. ")
        parts = [normalized, ",".join(sorted(groups)), index, prompt, model]
        return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()

    def get(self, key: str) -> str | None:
        stored, answer = self.entries.get(key, (0.0, None))
        return answer if time.time() - stored < self.seconds else None

    def put(self, key: str, answer: str) -> None:
        self.entries[key] = (time.time(), answer)


def cache_demo() -> None:
    cache = AnswerCache()
    setup = {"index": "docs-v1", "prompt": "p1", "model": "gpt-6-luna"}
    requests = [
        ("How heavy is the Ridge 2?", {"public"}, setup, "first time"),
        ("how heavy is the  ridge 2", {"public"}, setup, "same question, typed differently"),
        ("How heavy is the Ridge 3?", {"public"}, setup, "one character apart, another answer"),
        ("What's the weight of the Ridge 2?", {"public"}, setup, "same meaning, other words"),
        ("How heavy is the Ridge 2?", {"public", "staff"}, setup, "may see more documents"),
        ("How heavy is the Ridge 2?", {"public"}, setup | {"index": "docs-v2"}, "documents were updated"),
    ]
    for question, groups, versions, note in requests:
        key = cache.key(question, groups=groups, **versions)
        hit = cache.get(key) is not None
        if not hit:
            cache.put(key, "(the model's answer)")
        print(f"{'hit ' if hit else 'miss'}  {question:<36}{note}")


def measure(limit: int, k: int, model: str) -> None:
    from evaluate_answers import ANSWER_PROMPT, format_sources
    from evaluate_retrieval import HERE, build_searches, read_jsonl
    from openai import OpenAI

    client = OpenAI()
    chunks = {c["id"]: c for c in read_jsonl(HERE / "data" / "chunks.jsonl")}
    search = build_searches(list(chunks.values()), keyword_only=True)["bm25+title"]
    print(f"{model}, {k} chunks\n\n{'search':>8}{'1st word':>10}{'total':>8}{'in':>7}{'out':>6}{'cost':>11}")
    for test in read_jsonl(HERE / "data" / "testset.jsonl")[:limit]:
        start = time.perf_counter()
        sources = format_sources(search(test["question"])[:k], chunks)
        searched, first, usage = time.perf_counter(), None, None
        stream = client.responses.create(
            model=model, stream=True,
            # These prompts are never repeated, so don't pay for writing them to the cache.
            prompt_cache_options={"mode": "explicit"},
            input=[{"role": "developer", "content": ANSWER_PROMPT},
                   {"role": "user", "content": f"<sources>\n{sources}\n</sources>\n\n{test['question']}"}])
        for event in stream:
            if event.type == "response.output_text.delta" and first is None:
                first = time.perf_counter()  # from here on, the user has something to read
            elif event.type == "response.completed":
                usage = event.response.usage
        end = time.perf_counter()
        if usage is None or first is None:
            sys.exit("The stream ended without a complete answer")
        cached, written = usage.input_tokens_details.cached_tokens, usage.input_tokens_details.cache_write_tokens
        cost = price(model, usage.input_tokens - cached - written, usage.output_tokens, cached, written)
        print(f"{searched - start:>7.3f}s{first - start:>9.2f}s{end - start:>7.2f}s"
              f"{usage.input_tokens:>7}{usage.output_tokens:>6}{'$' + format(cost, '.6f'):>11}  {test['question']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Estimate, cache and measure a RAG system.")
    commands = parser.add_subparsers(dest="command", required=True)
    sub = commands.add_parser("estimate", help="cost of 1,000 questions with different settings")
    sub.add_argument("--fixed", type=int, default=1500, help="tokens of rules and examples")
    sub.add_argument("--chunks", type=int, default=15)
    sub.add_argument("--chunk", type=int, default=400, help="tokens per chunk")
    sub.add_argument("--question", type=int, default=30)
    sub.add_argument("--answer", type=int, default=200)
    sub.add_argument("--hit-rate", type=float, default=0.2, help="share of questions in the answer cache")
    commands.add_parser("cache", help="what an answer cache may and may not reuse")
    sub = commands.add_parser("measure", help="time and price real calls (needs an API key)")
    sub.add_argument("--limit", type=int, default=5)
    sub.add_argument("--k", type=int, default=5)
    sub.add_argument("--model", choices=PRICES, default="gpt-6-luna")
    args = parser.parse_args()

    if args.command == "estimate":
        estimate(args.fixed, args.chunks, args.chunk, args.question, args.answer, args.hit_rate)
    elif args.command == "cache":
        cache_demo()
    else:
        measure(args.limit, args.k, args.model)


if __name__ == "__main__":
    main()
