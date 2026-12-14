"""Query rewriting, multi-query expansion and HyDE for the Practical RAG Guide (Part 3).

Searches a small help-centre index five ways for the same question and prints where the
chunk that actually answers it ends up: the original question, a rewrite, several
expanded queries fused with reciprocal rank fusion, a hypothetical answer (HyDE), and
HyDE averaged with the question.

By default the rewrites and the hypothetical answer are stored in this file, so you only
need the local embedding model (downloaded by Chroma on first run), no API key. With
--live, a model generates them for any question you pass.

    pip install -r examples/requirements.txt
    python examples/03-advanced/query_transforms.py
    export OPENAI_API_KEY=...
    python examples/03-advanced/query_transforms.py --live "My sleeping mat is flat every morning"
"""

from __future__ import annotations

import argparse
import os

import numpy as np

MODEL = os.environ.get("OPENAI_MODEL", "gpt-6-luna")

# Help pages are written in the shop's vocabulary; customers ask in their own words.
CHUNKS = {
    "condensation": "Condensation: moisture from your breath and damp gear collects on the inner "
                    "side of the flysheet on cold, still nights. Open the vents and pitch the "
                    "inner and outer layers so they don't touch.",
    "reproofing": "Reproofing: when water stops beading on the flysheet, wash it with a technical "
                  "cleaner and apply a DWR spray to restore water repellency.",
    "seam-sealing": "Seam sealing: if water comes through along the stitching during rain, apply "
                    "seam sealer to the seams on the inside of the flysheet and let it cure.",
    "hydrostatic-head": "Hydrostatic head: the water column, in millimetres, a fabric resists "
                        "before water passes through. All our flysheets are rated at least 3,000 mm.",
    "footprint": "Footprints: a groundsheet protector under the tent floor stops abrasion and "
                 "keeps ground water from pooling under the tent.",
    "mat-valves": "Self-inflating mats: if a mat goes soft overnight, check the valve is closed "
                  "and search for a puncture by submerging it in water.",
    "guy-lines": "Guy lines: peg out every guy line in wind so the flysheet stays taut and "
                 "doesn't flap against the inner tent.",
    "pitching": "Pitching: choose flat ground away from hollows, face the door away from the "
                "wind, and pitch the flysheet first in rain.",
    "returns": "Returns: unused gear can be returned within 30 days with the receipt.",
    "repairs": "Repairs: tents and backpacks bought from us are repaired free for two years.",
}
TARGET = "condensation"
QUESTION = "Why is the inside of my tent soaking wet in the morning when it didn't even rain?"

# What a model might return for QUESTION with the prompts below (used without --live).
STORED = {
    "rewrite": "Why does moisture collect on the inside of a tent overnight without rain?",
    "expansions": [
        "Why does a tent get wet inside overnight when it hasn't rained?",
        "tent condensation on the inside of the flysheet in the morning",
        "how to stop moisture building up inside a tent at night",
        "is water inside my tent a leak or condensation",
    ],
    "hypothetical": "Water on the inside of the tent after a dry night is almost always "
                    "condensation. Warm, moist air from your breath meets the cold flysheet and "
                    "turns to droplets. Improve ventilation by opening the vents and keep the "
                    "inner tent from touching the flysheet.",
}

REWRITE_PROMPT = """Rewrite this customer question as a search query for an outdoor shop's help
centre. Use the terms a help article would use. Keep every detail the customer gave.
Reply with the query only.

Question: {question}"""

EXPAND_PROMPT = """Write 4 different search queries that could find help articles answering this
customer question. Vary the wording: one close to the original, one using technical terms, one
about how to fix the problem, one about what might cause it. One query per line, no numbering.

Question: {question}"""

HYDE_PROMPT = """Write a short paragraph (3 sentences) from an outdoor shop's help centre that
answers this question. Write it as the help article would, even if you are unsure of details.

Question: {question}"""


def build_collection(embedding_function):
    import chromadb

    collection = chromadb.EphemeralClient().get_or_create_collection(
        "help-centre", configuration={"hnsw": {"space": "cosine"}},
        embedding_function=embedding_function,
    )
    collection.add(ids=list(CHUNKS), documents=list(CHUNKS.values()))
    return collection


def search(collection, vector, n: int) -> list[str]:
    """Chunk IDs ranked by cosine distance to one vector, closest first."""
    return collection.query(query_embeddings=[vector], n_results=n)["ids"][0]


def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60) -> list[str]:
    """Merge several ranked lists. Each list gives a chunk 1 / (k + rank); scores add up,
    so a chunk ranked fairly high by many queries beats one ranked first by only one."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)


def generate(client, prompt: str) -> str:
    return client.responses.create(model=MODEL, input=prompt).output_text.strip()


def transforms(question: str, live: bool) -> dict:
    if not live:
        return STORED
    from openai import OpenAI

    client = OpenAI()  # reads OPENAI_API_KEY; the three calls are independent and could run in parallel
    expansions = generate(client, EXPAND_PROMPT.format(question=question)).splitlines()
    return {
        "rewrite": generate(client, REWRITE_PROMPT.format(question=question)),
        "expansions": [line.strip() for line in expansions if line.strip()],
        "hypothetical": generate(client, HYDE_PROMPT.format(question=question)),
    }


def compare(collection, embed, question: str, t: dict, target: str | None, k: int = 3) -> None:
    n = len(CHUNKS)  # rank everything, so we can see where the target lands
    question_vector = embed([question])[0]
    hyde_vector = embed([t["hypothetical"]])[0]
    averaged = (np.asarray(question_vector) + np.asarray(hyde_vector)) / 2

    results = {
        "Original question": (search(collection, question_vector, n), "0 calls, 1 embedding"),
        "Rewritten query": (search(collection, embed([t["rewrite"]])[0], n), "1 call, 1 embedding"),
        "Multi-query + RRF": (
            reciprocal_rank_fusion([search(collection, v, n) for v in embed(t["expansions"])]),
            f"1 call, {len(t['expansions'])} embeddings and searches",
        ),
        "HyDE": (search(collection, hyde_vector, n), "1 call, 1 embedding"),
        "HyDE + question average": (search(collection, averaged, n), "1 call, 2 embeddings"),
    }

    print(f"Question: {question}\n")
    print(f"Rewrite:      {t['rewrite']}")
    print("Expansions:   " + "\n              ".join(t["expansions"]))
    print(f"Hypothetical: {t['hypothetical']}\n")
    for name, (ranking, cost) in results.items():
        where = f"  {target} at rank {ranking.index(target) + 1}" if target else ""
        print(f"{name:<24} top-{k}: {', '.join(ranking[:k]):<48}{where}   ({cost})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare query transformations.")
    parser.add_argument("question", nargs="?", default=QUESTION)
    parser.add_argument("--live", action="store_true", help="generate transforms with a model")
    args = parser.parse_args()
    if not args.live and args.question != QUESTION:
        parser.error("stored transforms only fit the default question; add --live")

    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

    embed = DefaultEmbeddingFunction()  # all-MiniLM-L6-v2, run locally by Chroma
    collection = build_collection(embed)
    target = TARGET if args.question == QUESTION else None
    compare(collection, embed, args.question, transforms(args.question, args.live), target)


if __name__ == "__main__":
    main()
