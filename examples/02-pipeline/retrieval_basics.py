"""Retrieval basics demo for the Practical RAG Guide (Part 2).

Runs the same question three ways over a small shop knowledge base: plain top-k,
top-k with a distance threshold, and maximal marginal relevance (MMR), then asks
an off-topic question to show what a threshold is for.

    pip install -r examples/requirements.txt
    python examples/02-pipeline/retrieval_basics.py
    python examples/02-pipeline/retrieval_basics.py "Do you repair backpacks?" --lambda-mult 0.3
"""

from __future__ import annotations

import argparse

import chromadb
import numpy as np
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

# A small knowledge base with a realistic flaw: three chunks say almost the same
# thing about returns (current policy, an FAQ entry and an archived old policy).
CHUNKS = [
    ("returns-policy", "Returns policy", "Unused gear can be returned within 30 days with the "
     "receipt. Tents and sleeping bags that have been used outdoors can't be returned."),
    ("returns-faq", "FAQ", "How long do I have to return something? You have 30 days, as long "
     "as the item is unused and you still have the receipt."),
    ("returns-2024", "Returns policy (archived 2024)", "Items in unused condition may be "
     "returned within 30 days of purchase. Proof of purchase is required for all returns."),
    ("repairs", "Repairs", "Tents and backpacks bought from us are repaired free of charge for "
     "two years, including tents that have been used. After that, repairs are charged at cost."),
    ("rental", "Gear rental", "Tents, stoves and packs can be rented by the weekend. A "
     "refundable deposit of 50 euros per item is taken when you collect the gear."),
    ("shipping", "Shipping", "Orders over 80 euros ship free within the EU. Express delivery "
     "costs 12 euros and arrives the next working day."),
    ("membership", "Trail Club", "Trail Club members get 10% off full-price items and early "
     "access to the spring sale. Membership is free."),
    ("stoves", "Stove safety", "Never run a stove inside a closed tent: burning fuel produces "
     "carbon monoxide. Cook in the open or under a well-ventilated porch."),
    ("sleeping-bags", "Sleeping bags", "Choose a sleeping bag by its comfort rating, the "
     "temperature at which an average sleeper stays warm in a relaxed position."),
    ("gift-cards", "Gift cards", "Gift cards are valid for three years and can't be exchanged "
     "for cash. They can be used in the shop and online."),
]


def build_collection(embedding_function):
    client = chromadb.EphemeralClient()
    collection = client.get_or_create_collection(
        "shop-kb", configuration={"hnsw": {"space": "cosine"}}, embedding_function=embedding_function
    )
    collection.add(
        ids=[chunk_id for chunk_id, _, _ in CHUNKS],
        documents=[text for _, _, text in CHUNKS],
        metadatas=[{"section": section} for _, section, _ in CHUNKS],
    )
    return collection


def search(collection, query_vector, n: int) -> list[dict]:
    """Plain top-n nearest neighbours, with their vectors (MMR needs them)."""
    result = collection.query(
        query_embeddings=[query_vector], n_results=n,
        include=["documents", "metadatas", "distances", "embeddings"],
    )
    return [
        {"id": chunk_id, "section": meta["section"], "distance": distance, "vector": np.asarray(vector)}
        for chunk_id, meta, distance, vector in zip(
            result["ids"][0], result["metadatas"][0], result["distances"][0], result["embeddings"][0]
        )
    ]


def apply_threshold(hits: list[dict], max_distance: float) -> list[dict]:
    """Keep only hits closer than max_distance. May return nothing, and that's the point."""
    return [hit for hit in hits if hit["distance"] <= max_distance]


def mmr(query_vector, hits: list[dict], k: int, lambda_mult: float = 0.5) -> list[dict]:
    """Maximal marginal relevance: pick hits one at a time, each time taking the one
    that best balances relevance to the query against similarity to what's already
    picked. lambda_mult = 1 is plain top-k; lower values favour variety."""
    def unit(v):
        return v / np.linalg.norm(v, axis=-1, keepdims=True)

    query = unit(np.asarray(query_vector))
    vectors = unit(np.stack([hit["vector"] for hit in hits]))
    relevance = vectors @ query                    # cosine similarity to the question
    chosen: list[int] = []
    remaining = list(range(len(hits)))
    while remaining and len(chosen) < k:
        if chosen:  # how close is each candidate to its nearest already-chosen hit?
            redundancy = (vectors[remaining] @ vectors[chosen].T).max(axis=1)
        else:
            redundancy = np.zeros(len(remaining))
        scores = lambda_mult * relevance[remaining] - (1 - lambda_mult) * redundancy
        best = remaining[int(np.argmax(scores))]
        chosen.append(best)
        remaining.remove(best)
    return [hits[i] for i in chosen]


def show(title: str, hits: list[dict]) -> None:
    print(f"\n{title}")
    if not hits:
        print("  (nothing close enough: the app should say it doesn't know)")
    for rank, hit in enumerate(hits, start=1):
        print(f"  {rank}. {hit['distance']:.3f}  {hit['id']:<15} {hit['section']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare top-k, a distance threshold and MMR.")
    parser.add_argument("question", nargs="?", default="Can I return a tent after a camping trip?")
    parser.add_argument("--k", type=int, default=3, help="results to return")
    parser.add_argument("--fetch-k", type=int, default=8, help="candidates MMR chooses from")
    parser.add_argument("--max-distance", type=float, default=0.6, help="cosine distance cut-off")
    parser.add_argument("--lambda-mult", type=float, default=0.5, help="MMR: 1 = relevance only")
    args = parser.parse_args()

    embed = DefaultEmbeddingFunction()  # all-MiniLM-L6-v2, run locally by Chroma
    collection = build_collection(embed)

    query_vector = embed([args.question])[0]
    candidates = search(collection, query_vector, n=args.fetch_k)  # sorted, closest first

    print(f"Question: {args.question}   (distance: smaller is closer)")
    show(f"Top-{args.k}", candidates[:args.k])
    show(f"Top-{args.k} with max distance {args.max_distance}",
         apply_threshold(candidates[:args.k], args.max_distance))
    show(f"MMR: {args.k} of the closest {args.fetch_k}, lambda_mult {args.lambda_mult}",
         mmr(query_vector, candidates, args.k, args.lambda_mult))

    off_topic = "What will the weather be like in Oslo tomorrow?"
    hits = search(collection, embed([off_topic])[0], n=args.k)
    print(f"\nOff-topic question: {off_topic}")
    show(f"Top-{args.k}", hits)
    show(f"Top-{args.k} with max distance {args.max_distance}", apply_threshold(hits, args.max_distance))


if __name__ == "__main__":
    main()
