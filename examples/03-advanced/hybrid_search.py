"""Hybrid search for the Practical RAG Guide (Part 3).

Searches a small help centre with BM25 (keywords), with embeddings (meaning), and with
both merged by reciprocal rank fusion. The default questions include a product code, a
question in everyday words, and one that mixes the two. BM25 is written out in full so you
can see what it counts; the guide page shows a library you'd use for a real collection.

    pip install -r examples/requirements.txt
    python examples/03-advanced/hybrid_search.py
    python examples/03-advanced/hybrid_search.py "spare pole for the RDG-3" --vector-weight 0.5
    python examples/03-advanced/hybrid_search.py --keyword-only     # no model download
"""

from __future__ import annotations

import argparse
import math
import re
from collections import Counter

CHUNKS = {
    "poles-rdg2": "Replacement poles for the Ridge 2 tent (model RDG-2): order part PL-8520, a set "
                  "of two 8.5 mm aluminium poles.",
    "poles-rdg3": "Replacement poles for the Ridge 3 tent (model RDG-3): order part PL-8530, a set "
                  "of three 8.5 mm aluminium poles.",
    "stove-e07": "Stove display shows E07: the fuel canister is too cold or nearly empty. Warm the "
                 "canister in your hands, then reconnect it.",
    "stove-e12": "Stove display shows E12: the igniter is blocked. Let the stove cool, then clean "
                 "the igniter with a dry brush.",
    "condensation": "Condensation: moisture from your breath collects on the inner side of the "
                    "flysheet on cold, still nights. Open the vents to let humid air escape.",
    "seam-sealing": "Seam sealing: if rain comes through along the stitching, apply sealer to the "
                    "seams on the inside of the flysheet and let it cure.",
    "pole-repair": "A bent or snapped pole can be splinted on the trail: slide the repair sleeve "
                   "over the break and tape both ends.",
    "bag-care": "Wash a down sleeping bag on a gentle cycle with down soap, then tumble dry on low "
                "with two clean tennis balls.",
    "returns": "Unused gear can be returned within 30 days with the receipt.",
    "repairs": "Tents and backpacks bought from us are repaired free of charge for two years.",
}

# Each question is paired with the chunk that answers it.
QUESTIONS = [
    ("What does E12 mean?", "stove-e12"),
    ("Why is everything damp in the morning when it was dry outside?", "condensation"),
    ("My RDG-3 has a snapped pole, which part do I order?", "poles-rdg3"),
]

STOPWORDS = set("a an and are as at be by can do does for from how i in is it my of on or the "
                "then to was what when which why with you your".split())


def tokenize(text: str) -> list[str]:
    """Lowercase words and numbers. Hyphenated codes such as RDG-3 stay in one piece."""
    words = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())
    return [word for word in words if word not in STOPWORDS]


class BM25:
    def __init__(self, chunks: dict[str, str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.counts = {chunk_id: Counter(tokenize(text)) for chunk_id, text in chunks.items()}
        self.lengths = {chunk_id: sum(counts.values()) for chunk_id, counts in self.counts.items()}
        self.average_length = sum(self.lengths.values()) / len(chunks)
        # In how many chunks does each word appear? Rare words are worth more.
        self.chunks_with = Counter(word for counts in self.counts.values() for word in counts)

    def idf(self, word: str) -> float:
        n = self.chunks_with[word]
        return math.log(1 + (len(self.counts) - n + 0.5) / (n + 0.5))

    def score(self, query: str, chunk_id: str) -> float:
        counts = self.counts[chunk_id]
        length_factor = 1 - self.b + self.b * self.lengths[chunk_id] / self.average_length
        return sum(
            self.idf(word) * counts[word] / (counts[word] + self.k1 * length_factor)
            for word in tokenize(query) if word in counts
        )

    def search(self, query: str) -> list[str]:
        """Chunk IDs, best first. Chunks that share no word with the query are left out."""
        scores = {chunk_id: self.score(query, chunk_id) for chunk_id in self.counts}
        matches = [chunk_id for chunk_id, score in scores.items() if score > 0]
        return sorted(matches, key=scores.get, reverse=True)


class VectorSearch:
    def __init__(self, chunks: dict[str, str], embedding_function=None):
        import chromadb
        from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

        self.collection = chromadb.EphemeralClient().get_or_create_collection(
            "hybrid-demo", configuration={"hnsw": {"space": "cosine"}},
            embedding_function=embedding_function or DefaultEmbeddingFunction(),
        )
        self.collection.upsert(ids=list(chunks), documents=list(chunks.values()))

    def search(self, query: str, n: int) -> list[str]:
        return self.collection.query(query_texts=[query], n_results=n)["ids"][0]


def weighted_rrf(rankings: list[tuple[list[str], float]], k: int = 60) -> list[str]:
    """Merge (ranking, weight) pairs. Only positions count, so BM25 scores and cosine
    distances never have to be put on the same scale."""
    scores: dict[str, float] = {}
    for ranking, weight in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + weight / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)


def show(name: str, ranking: list[str], target: str | None) -> None:
    where = ""
    if target:
        position = f"rank {ranking.index(target) + 1}" if target in ranking else "not found"
        where = f"  -> {target}: {position}"
    print(f"  {name:<8} {', '.join(ranking[:3]) or '(no matching words)':<42}{where}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare keyword, vector and hybrid search.")
    parser.add_argument("question", nargs="?", help="your own question instead of the defaults")
    parser.add_argument("--candidates", type=int, default=5, help="results taken from each search")
    parser.add_argument("--vector-weight", type=float, default=1.0, help="BM25 always has weight 1")
    parser.add_argument("--keyword-only", action="store_true", help="skip the embedding model")
    args = parser.parse_args()

    bm25 = BM25(CHUNKS)
    vectors = None if args.keyword_only else VectorSearch(CHUNKS)

    for question, target in [(args.question, None)] if args.question else QUESTIONS:
        print(f"\n{question}")
        # Best-scoring words first: these are what BM25 is really searching for.
        words = sorted(set(tokenize(question)) & set(bm25.chunks_with), key=bm25.idf, reverse=True)
        print("  words    " + (", ".join(f"{w} ({bm25.idf(w):.2f})" for w in words) or "none"))
        keyword = bm25.search(question)[:args.candidates]
        show("BM25", keyword, target)
        if vectors:
            semantic = vectors.search(question, args.candidates)
            show("Vector", semantic, target)
            show("Hybrid", weighted_rrf([(keyword, 1.0), (semantic, args.vector_weight)]), target)


if __name__ == "__main__":
    main()
