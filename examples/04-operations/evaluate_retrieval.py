"""Retrieval evaluation for the Practical RAG Guide (Part 4).

Runs several searches over the same test set and reports hit rate, recall and MRR, split
by type of question, plus the questions where two searches disagree. Needed facts are
stored as short quotes, not chunk IDs, so the test set survives a change of chunking.

    pip install -r examples/requirements.txt
    python examples/04-operations/evaluate_retrieval.py --keyword-only   # no model download
    python examples/04-operations/evaluate_retrieval.py
    python examples/04-operations/evaluate_retrieval.py --k 5 --compare bm25+title hybrid
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "03-advanced"))
from hybrid_search import BM25, VectorSearch, weighted_rrf  # noqa: E402

DEPTH = 10  # how far down the ranking we look for MRR


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def normalize(text: str) -> str:
    """Ignore case and line breaks, so a quote still matches after re-chunking."""
    return " ".join(text.lower().split())


def score(ranking: list[str], evidence: list[str], chunks: dict[str, str], k: int) -> dict[str, float]:
    """Metrics for one question. `evidence` holds one quote per fact the answer needs."""
    facts = [normalize(quote) for quote in evidence]
    texts = [normalize(chunks[chunk_id]) for chunk_id in ranking[:max(k, DEPTH)]]
    found = sum(any(fact in text for text in texts[:k]) for fact in facts)
    first = next((rank for rank, text in enumerate(texts[:DEPTH], start=1)
                  if any(fact in text for fact in facts)), None)
    return {
        "hit": float(found > 0),             # at least one fact in the top k
        "recall": found / len(facts),        # share of the facts in the top k
        "mrr": 1 / first if first else 0.0,  # 1 for rank 1, 0.5 for rank 2, ...
    }


def interval(rate: float, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval: the range a hit rate measured on n questions could really be in."""
    center = (rate + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(rate * (1 - rate) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return center - half, center + half


def mean(rows: list[dict], metric: str) -> float:
    return sum(row[metric] for row in rows) / len(rows)


def build_searches(chunks: list[dict], keyword_only: bool) -> dict:
    """Each search takes a question and returns chunk IDs, best first."""
    plain = {c["id"]: c["text"] for c in chunks}
    titled = {c["id"]: f"{c['title']}\n{c['text']}" for c in chunks}
    bm25_plain, bm25_titled = BM25(plain), BM25(titled)
    searches = {"bm25": bm25_plain.search, "bm25+title": bm25_titled.search}
    if not keyword_only:
        vectors = VectorSearch(titled)
        searches["vector"] = lambda q: vectors.search(q, DEPTH)
        searches["hybrid"] = lambda q: weighted_rrf(
            [(bm25_titled.search(q)[:DEPTH], 1.0), (vectors.search(q, DEPTH), 1.0)])
    return searches


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare searches on a test set.")
    parser.add_argument("--k", type=int, default=3, help="how many chunks reach the prompt")
    parser.add_argument("--chunks", type=Path, default=HERE / "data" / "chunks.jsonl")
    parser.add_argument("--testset", type=Path, default=HERE / "data" / "testset.jsonl")
    parser.add_argument("--keyword-only", action="store_true", help="skip the embedding model")
    parser.add_argument("--compare", nargs=2, metavar=("A", "B"), help="default: first and last search")
    args = parser.parse_args()

    chunks = read_jsonl(args.chunks)
    texts = {c["id"]: c["text"] for c in chunks}
    # Questions without evidence have no right chunk. They test the answer, not the search.
    tests = [t for t in read_jsonl(args.testset) if t["evidence"]]
    for test in tests:  # a quote that matches nothing would count as a miss forever
        for quote in test["evidence"]:
            if not any(normalize(quote) in normalize(text) for text in texts.values()):
                sys.exit(f"{test['id']}: no chunk contains the quote {quote!r}")

    searches = build_searches(chunks, args.keyword_only)
    results = {name: {t["id"]: score(search(t["question"]), t["evidence"], texts, args.k) for t in tests}
               for name, search in searches.items()}

    print(f"{len(tests)} questions, {len(chunks)} chunks\n")
    print(f"{'search':<12}{f'hit@{args.k}':>7}  {'(95% range)':<13}{f'recall@{args.k}':>9}{f'MRR@{DEPTH}':>8}")
    for name, by_id in results.items():
        rows = list(by_id.values())
        low, high = interval(mean(rows, "hit"), len(rows))
        print(f"{name:<12}{mean(rows, 'hit'):>7.2f}  {f'({low:.2f}-{high:.2f})':<13}"
              f"{mean(rows, 'recall'):>9.2f}{mean(rows, 'mrr'):>8.2f}")

    groups = defaultdict(list)
    for test in tests:
        groups[test["type"]].append(test["id"])
    print(f"\nrecall@{args.k} by type of question")
    for group, ids in groups.items():
        cells = "  ".join(f"{name} {mean([by_id[i] for i in ids], 'recall'):.2f}"
                          for name, by_id in results.items())
        print(f"  {group:<14}(n={len(ids)})  {cells}")

    a, b = args.compare or (list(searches)[0], list(searches)[-1])
    if a not in results or b not in results:
        sys.exit(f"--compare needs two of: {', '.join(results)}")
    print(f"\n{a} against {b}, recall@{args.k} per question")
    for label, sign in ((f"better with {b}", 1), (f"better with {a}", -1)):
        changed = [t for t in tests
                   if (results[b][t["id"]]["recall"] - results[a][t["id"]]["recall"]) * sign > 0]
        print(f"  {label}: {len(changed)}")
        for test in changed:
            print(f"    {test['id']} {test['question']}")
    both_miss = [t for t in tests if results[a][t["id"]]["recall"] < 1 and results[b][t["id"]]["recall"] < 1]
    print(f"  incomplete with both: {len(both_miss)}")
    for test in both_miss:
        print(f"    {test['id']} {test['question']}")


if __name__ == "__main__":
    main()
