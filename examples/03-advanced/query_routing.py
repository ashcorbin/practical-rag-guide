"""Query routing for the Practical RAG Guide (Part 3).

Sends each question to the right place: the product index, the help index, an order lookup
that isn't an index at all, or several indexes at once. Tries the cheapest router first: a
rule, then similarity to example questions, then (with --live) a model. If none of them is
sure, it searches every index and merges the results.

    pip install -r examples/requirements.txt
    python examples/03-advanced/query_routing.py
    python examples/03-advanced/query_routing.py "Is the Ridge 3 heavy?" --min-margin 0.1
    export OPENAI_API_KEY=...
    python examples/03-advanced/query_routing.py --live
"""

from __future__ import annotations

import argparse
import os
import re
from typing import Literal

import numpy as np
from pydantic import BaseModel, Field

MODEL = os.environ.get("OPENAI_MODEL", "gpt-6-luna")

INDEXES = {
    "products": {
        "ridge-3": "Ridge 3: three-person tent, 2.4 kg, with a deep porch for wet gear.",
        "fell-down": "Fell down sleeping bag: 900 g, comfortable down to -5 degrees.",
        "pocket-stove": "Pocket gas stove: 85 g, folds to the size of a fist.",
    },
    "help": {
        "returns": "Unused gear can be returned within 30 days with the receipt.",
        "repairs": "Tents and backpacks bought from us are repaired free of charge for two years.",
        "shipping": "Orders over 80 euros ship free within the EU. Delivery takes 2 to 4 days.",
    },
}

# Example questions for the similarity router. Take these from real logs, not your imagination.
EXAMPLES = {
    "products": ["How much does this tent weigh?", "Which sleeping bag is warm enough for winter?",
                 "Do you have a small stove for hiking?", "What size is the two-person tent?"],
    "help": ["How do I send something back?", "What does delivery cost?",
             "Is my backpack still under warranty?", "Can I get a refund without a receipt?"],
}

# Questions with the route a person would choose. "products+help" needs both indexes.
TEST_SET = [
    ("Where is my order LK-20417?", "orders"),
    ("How many grams is the pocket stove?", "products"),
    ("My zip broke after a year, do you fix that?", "help"),
    ("How cold can it get before I need a warmer bag?", "products"),
    ("I changed my mind about a jacket, what now?", "help"),
    ("Is the Ridge 3 light, and can I return it if it's too heavy?", "products+help"),
    ("Can you write a poem about the sea?", "none"),
]

ORDER_NUMBER = re.compile(r"\bLK-\d{5}\b", re.IGNORECASE)


def route_by_rule(question: str) -> list[str] | None:
    """Certain or silent: an order number always means an order lookup."""
    return ["orders"] if ORDER_NUMBER.search(question) else None


class SimilarityRouter:
    """Compares a question with the example questions of each route."""

    def __init__(self, embed, min_similarity: float, min_margin: float):
        self.embed, self.min_similarity, self.min_margin = embed, min_similarity, min_margin
        self.examples = {route: self.vectors(texts) for route, texts in EXAMPLES.items()}

    def vectors(self, texts: list[str]) -> np.ndarray:
        vectors = np.asarray(self.embed(texts))
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    def scores(self, question: str) -> dict[str, float]:
        """Cosine similarity to the closest example of each route."""
        query = self.vectors([question])[0]
        return {route: float((examples @ query).max()) for route, examples in self.examples.items()}

    def route(self, question: str) -> list[str] | None:
        """One route if it's close enough and clearly ahead of the next one, otherwise None."""
        scores = self.scores(question)
        best, second = sorted(scores, key=scores.get, reverse=True)[:2]
        close = scores[best] >= self.min_similarity
        clear = scores[best] - scores[second] >= self.min_margin
        return [best] if close and clear else None


class Route(BaseModel):
    destinations: list[Literal["products", "help", "orders"]] = Field(
        description="Every source needed to answer. Empty if none of them fits.")


INSTRUCTIONS = """Decide which sources are needed to answer a customer's question to an outdoor shop.
- products: descriptions of tents, sleeping bags and stoves: size, weight, warmth, features
- help: shop policies: returns, refunds, repairs, warranty, shipping. Not product features.
- orders: status of one existing order. Only if the customer gives an order number.
Choose more than one only if the question has parts that need different sources. Return an empty
list if the question has nothing to do with the shop. Don't answer the question."""


def route_by_model(question: str) -> list[str] | None:
    from openai import OpenAI

    response = OpenAI().responses.parse(  # reads OPENAI_API_KEY
        model=MODEL, instructions=INSTRUCTIONS, input=question, text_format=Route)
    if response.output_parsed is None:  # for example after a refusal
        return None
    return list(dict.fromkeys(response.output_parsed.destinations))  # no duplicates


def choose_route(question: str, similarity: SimilarityRouter, live: bool) -> tuple[list[str], str]:
    """The first router that is sure decides. Returns the route and who chose it."""
    routers = [("rule", route_by_rule), ("similarity", similarity.route)]
    if live:
        routers.append(("model", route_by_model))
    for name, router in routers:
        route = router(question)
        if route is not None:  # an empty list is a decision too: nothing fits
            return route, name
    return list(INDEXES), "fallback"


def build_indexes(embedding_function) -> dict:
    import chromadb

    client = chromadb.EphemeralClient()
    collections = {}
    for name, chunks in INDEXES.items():
        collections[name] = client.get_or_create_collection(
            f"routing-{name}", configuration={"hnsw": {"space": "cosine"}},
            embedding_function=embedding_function)
        collections[name].upsert(ids=list(chunks), documents=list(chunks.values()))
    return collections


def answer_sources(question: str, route: list[str], collections: dict, k: int = 2) -> list[str]:
    """Run the chosen route. Results from several indexes take turns, so each gets a place."""
    if not route:
        return ["(no search: tell the user what this assistant can help with)"]
    found = []
    if "orders" in route:
        match = ORDER_NUMBER.search(question)
        # Also check in an app that the order belongs to the signed-in user.
        found.append(f"order system: status of {match.group().upper()}" if match
                     else "(ask the user for the order number)")
    rankings = [[f"{name}/{chunk_id}" for chunk_id in
                 collections[name].query(query_texts=[question], n_results=k)["ids"][0]]
                for name in route if name in collections]
    return found + [chunk for turn in zip(*rankings) for chunk in turn]


def main() -> None:
    parser = argparse.ArgumentParser(description="Route questions to the right source.")
    parser.add_argument("question", nargs="?", help="your own question instead of the test set")
    parser.add_argument("--live", action="store_true", help="ask a model when the others are unsure")
    parser.add_argument("--min-similarity", type=float, default=0.35)
    parser.add_argument("--min-margin", type=float, default=0.05)
    args = parser.parse_args()

    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

    embed = DefaultEmbeddingFunction()  # all-MiniLM-L6-v2, run locally by Chroma
    similarity = SimilarityRouter(embed, args.min_similarity, args.min_margin)
    collections = build_indexes(embed)

    reached = exact = 0
    questions = [(args.question, None)] if args.question else TEST_SET
    for question, expected in questions:
        route, chosen_by = choose_route(question, similarity, args.live)
        scores = ", ".join(f"{name} {score:.2f}" for name, score in similarity.scores(question).items())
        print(f"\n{question}")
        print(f"  Similarity: {scores}")
        print(f"  Route:      {' + '.join(route) or 'none'} (decided by: {chosen_by})")
        if expected:
            wanted = set() if expected == "none" else set(expected.split("+"))
            exact += set(route) == wanted
            reached += wanted <= set(route)  # searching too much still reaches the answer
            print(f"  Expected:   {expected.replace('+', ' + ')}")
        print(f"  Sources:    {', '.join(answer_sources(question, route, collections))}")

    if not args.question:
        print(f"\nExactly right: {exact}/{len(questions)}."
              f" Every needed source included: {reached}/{len(questions)}.")


if __name__ == "__main__":
    main()
