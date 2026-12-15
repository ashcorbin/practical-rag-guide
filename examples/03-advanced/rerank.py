"""Reranking with a cross-encoder for the Practical RAG Guide (Part 3).

Retrieves a wide set of candidates with embeddings, then lets a cross-encoder read each
one next to the question and reorder them. Prints both orders, how far each chunk moved,
and how long each stage took. Both models run locally, so no API key is needed.

    pip install -r examples/requirements.txt
    python examples/03-advanced/rerank.py
    python examples/03-advanced/rerank.py "How do I dry a down bag?" --candidates 8 --keep 3
"""

from __future__ import annotations

import argparse
import os
import time

# Small, English only, trained on search questions. Any CrossEncoder model name works.
MODEL = os.environ.get("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L6-v2")

# Several chunks are about stoves and tents. Only one says what to do in the porch.
CHUNKS = {
    "stove-inside": "Never light a stove inside the sleeping area of a tent. Burning fuel gives "
                    "off carbon monoxide, which has no smell.",
    "stove-porch": "Cooking in the porch is possible with the outer door fully open, the stove "
                   "on level ground and at least 50 cm between the flame and the fabric.",
    "stove-wind": "In strong wind, set the stove up behind a rock or a folding windshield. Don't "
                  "wrap the windshield around the gas canister.",
    "stove-fuel": "A 230 g gas canister boils roughly 12 litres of water. Plan one canister per "
                  "person for a weekend.",
    "stove-clean": "Clean the burner head with a dry brush after every trip and check the seal "
                   "for cracks before you attach a new canister.",
    "porch-size": "The Ridge 3 porch is 110 cm deep and fits two backpacks and wet boots. The "
                  "Ridge 2 porch is 70 cm deep.",
    "porch-pitch": "Pitch the tent with the porch facing away from the wind so rain doesn't blow "
                   "in when you open the door.",
    "tent-fabric": "The flysheet is silicone-coated nylon. It isn't flame retardant, and sparks "
                   "will melt holes in it.",
    "tent-vents": "Open both roof vents at night to reduce condensation, even when it rains.",
    "campsite-rules": "Many national parks ban open fires between May and September. Gas stoves "
                      "are usually allowed, but check with the park.",
    "bag-wash": "Wash a down sleeping bag with down soap on a gentle cycle.",
    "bag-dry": "Dry a down bag in a large tumble dryer on low heat with two tennis balls. It can "
               "take four hours until no clumps are left.",
}
QUESTION = "Can I cook in the porch of my tent when it's raining?"


def retrieve(question: str, n: int) -> list[str]:
    """Stage 1, the bi-encoder: compares vectors made separately for question and chunk."""
    import chromadb
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

    collection = chromadb.EphemeralClient().get_or_create_collection(
        "rerank-demo", configuration={"hnsw": {"space": "cosine"}},
        embedding_function=DefaultEmbeddingFunction(),
    )
    collection.upsert(ids=list(CHUNKS), documents=list(CHUNKS.values()))
    started = time.perf_counter()
    ids = collection.query(query_texts=[question], n_results=n)["ids"][0]
    print(f"Retrieved {len(ids)} candidates in {(time.perf_counter() - started) * 1000:.0f} ms")
    return ids


def rerank(question: str, candidates: list[str]) -> list[tuple[str, float]]:
    """Stage 2, the cross-encoder: reads the question and one chunk together, per candidate."""
    from sentence_transformers import CrossEncoder

    model = CrossEncoder(MODEL)  # in an app, load this once at startup
    started = time.perf_counter()
    results = model.rank(question, [CHUNKS[chunk_id] for chunk_id in candidates])
    print(f"Reranked  {len(candidates)} candidates in {(time.perf_counter() - started) * 1000:.0f} ms")
    # corpus_id is the position in the list we passed in, not our own chunk ID.
    return [(candidates[result["corpus_id"]], float(result["score"])) for result in results]


def main() -> None:
    parser = argparse.ArgumentParser(description="Retrieve wide, rerank, keep the best few.")
    parser.add_argument("question", nargs="?", default=QUESTION)
    parser.add_argument("--candidates", type=int, default=8, help="chunks passed to the reranker")
    parser.add_argument("--keep", type=int, default=3, help="chunks kept for the prompt")
    args = parser.parse_args()

    print(f"Question: {args.question}\n")
    candidates = retrieve(args.question, args.candidates)
    reranked = rerank(args.question, candidates)

    print(f"\n{'After':>5}  {'Before':>6}  {'Move':>4}  {'Score':>7}  Chunk")
    for after, (chunk_id, score) in enumerate(reranked, start=1):
        before = candidates.index(chunk_id) + 1
        move = f"{before - after:+d}" if before != after else "="
        print(f"{after:>5}  {before:>6}  {move:>4}  {score:>7.2f}  {chunk_id}")
        if after == args.keep and after < len(reranked):
            print("       " + "-" * 12 + " kept above, dropped below " + "-" * 12)

    without = set(candidates[:args.keep])
    print(f"\nOnly in the prompt because of reranking: "
          f"{', '.join(c for c, _ in reranked[:args.keep] if c not in without) or 'nothing new'}")


if __name__ == "__main__":
    main()
