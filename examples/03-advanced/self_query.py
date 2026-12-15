"""Metadata filtering and self-querying for the Practical RAG Guide (Part 3).

Turns a question such as "a light tent for three people under 400 euros" into a search
text plus filters, checks them, translates them to a Chroma `where` clause, and searches.
Access rules are added by code and never come from the model. If nothing matches, filters
are dropped one at a time and the output says which.

By default the model's output is stored in this file, so you need only the local embedding
model (downloaded by Chroma on first run), no API key. With --live, a model writes it.

    pip install -r examples/requirements.txt
    python examples/03-advanced/self_query.py
    export OPENAI_API_KEY=...
    python examples/03-advanced/self_query.py --live "Something to cook on, at most 50 euros"
"""

from __future__ import annotations

import argparse
import os
from typing import Literal

from pydantic import BaseModel, Field

MODEL = os.environ.get("OPENAI_MODEL", "gpt-6-luna")

# id, text, metadata. Prices and sizes live in metadata only, as numbers.
PRODUCTS = [
    ("ridge-2", "Ridge 2: light two-person tent for summer and autumn hikes.",
     {"category": "tent", "price_eur": 289, "people": 2, "in_stock": True, "audience": "public"}),
    ("ridge-3", "Ridge 3: light three-person tent with a deep porch for wet gear.",
     {"category": "tent", "price_eur": 379, "people": 3, "in_stock": True, "audience": "public"}),
    ("alto-3", "Alto 3: our lightest three-person tent, made for long routes where weight counts.",
     {"category": "tent", "price_eur": 649, "people": 3, "in_stock": True, "audience": "public"}),
    ("basecamp-4", "Basecamp 4: roomy four-person tent you can stand up in, for campsites by car.",
     {"category": "tent", "price_eur": 349, "people": 4, "in_stock": True, "audience": "public"}),
    ("meadow-4", "Meadow 4: simple four-person tent for fair-weather weekends.",
     {"category": "tent", "price_eur": 229, "people": 4, "in_stock": False, "audience": "public"}),
    ("fell-down", "Fell down sleeping bag: light and warm, comfortable down to -5 degrees.",
     {"category": "sleeping bag", "price_eur": 319, "in_stock": True, "audience": "public"}),
    ("trail-synth", "Trail synthetic sleeping bag: dries fast, good for damp summer nights.",
     {"category": "sleeping bag", "price_eur": 99, "in_stock": True, "audience": "public"}),
    ("pocket-stove", "Pocket gas stove: folds to the size of a fist, for one or two people.",
     {"category": "stove", "price_eur": 45, "in_stock": True, "audience": "public"}),
    ("group-stove", "Group stove: two burners for cooking for the whole campsite.",
     {"category": "stove", "price_eur": 119, "in_stock": True, "audience": "public"}),
    ("ridge-3-staff", "Staff note: the light three-person Ridge 3 tent goes on sale in January.",
     {"category": "tent", "price_eur": 379, "people": 3, "in_stock": True, "audience": "staff"}),
]


class ProductQuery(BaseModel):
    """What the model is allowed to ask for. Anything not listed here can't be filtered on."""
    search_text: str = Field(description="What to search for, without the conditions below.")
    category: Literal["tent", "sleeping bag", "stove"] | None = Field(
        description="Product category, or null if the question doesn't name one.")
    min_price_eur: float | None = Field(description="Lowest price in euros, or null.")
    max_price_eur: float | None = Field(description="Highest price in euros, or null.")
    min_people: int | None = Field(description="Number of people it must fit, or null.")
    in_stock_only: bool = Field(description="True only if the customer needs it available now.")


INSTRUCTIONS = """Turn a customer's question to an outdoor shop into a product search.
Set a filter only when the customer states that condition. If you are unsure, use null: a
missing filter is better than a wrong one. Words like "light", "warm" or "cheap" are not
filters; keep them in search_text."""

# What a model might return for two questions with the instructions above.
STORED = {
    "Do you have a light tent for three people under 400 euros?": ProductQuery(
        search_text="light three-person tent", category="tent", min_price_eur=None,
        max_price_eur=400, min_people=3, in_stock_only=False),
    "I need a tent for four for tomorrow, at most 250 euros": ProductQuery(
        search_text="four-person tent", category="tent", min_price_eur=None,
        max_price_eur=250, min_people=4, in_stock_only=True),
}


def plan_query(question: str) -> ProductQuery:
    from openai import OpenAI

    response = OpenAI().responses.parse(  # reads OPENAI_API_KEY
        model=MODEL, instructions=INSTRUCTIONS, input=question, text_format=ProductQuery)
    # No parsed output, for example after a refusal: fall back to a plain search.
    return response.output_parsed or ProductQuery(
        search_text=question, category=None, min_price_eur=None, max_price_eur=None,
        min_people=None, in_stock_only=False)


def build_conditions(query: ProductQuery) -> dict[str, dict]:
    """One named condition per filter. Values that make no sense are ignored."""
    low, high = query.min_price_eur, query.max_price_eur
    if low is not None and high is not None and low > high:
        low = high = None
    conditions = {}
    if query.category:
        conditions["category"] = {"category": query.category}
    if query.min_people and query.min_people > 0:
        conditions["people"] = {"people": {"$gte": query.min_people}}
    if query.in_stock_only:
        conditions["in stock"] = {"in_stock": True}
    if low is not None and low > 0:
        conditions["minimum price"] = {"price_eur": {"$gte": low}}
    if high is not None and high > 0:
        conditions["maximum price"] = {"price_eur": {"$lte": high}}
    return conditions


def to_where(conditions: list[dict]) -> dict:
    """Chroma wants a single condition as is, and two or more inside $and."""
    return conditions[0] if len(conditions) == 1 else {"$and": conditions}


def build_collection():
    import chromadb
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

    collection = chromadb.EphemeralClient().get_or_create_collection(
        "products", configuration={"hnsw": {"space": "cosine"}},
        embedding_function=DefaultEmbeddingFunction(),
    )
    ids, texts, metadatas = zip(*PRODUCTS)
    collection.upsert(ids=list(ids), documents=list(texts), metadatas=list(metadatas))
    return collection


def search(collection, text: str, where: dict, k: int) -> list[tuple[str, dict]]:
    result = collection.query(query_texts=[text], n_results=k, where=where)
    return list(zip(result["ids"][0], result["metadatas"][0]))


# Dropped in this order when nothing matches. Category stays: a stove is no use as a tent.
RELAX_ORDER = ["maximum price", "minimum price", "in stock", "people"]


def filtered_search(collection, query: ProductQuery, access: dict, k: int):
    """Search with every filter, then with fewer, until something matches."""
    conditions = build_conditions(query)
    dropped: list[str] = []
    while True:
        where = to_where([access, *conditions.values()])  # access is added every time
        hits = search(collection, query.search_text, where, k)
        droppable = [name for name in RELAX_ORDER if name in conditions]
        if hits or not droppable:
            return hits, where, dropped
        del conditions[droppable[0]]
        dropped.append(droppable[0])


def show(title: str, hits: list[tuple[str, dict]]) -> None:
    print(f"  {title}")
    for product_id, meta in hits:
        people = f", {meta['people']} people" if "people" in meta else ""
        stock = "in stock" if meta["in_stock"] else "sold out"
        print(f"    {product_id:<14} {meta['price_eur']:>4} euros{people}, {stock}, {meta['audience']}")
    if not hits:
        print("    (nothing)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Turn questions into filtered searches.")
    parser.add_argument("question", nargs="?", help="your own question (needs --live)")
    parser.add_argument("--live", action="store_true", help="let a model write the filters")
    parser.add_argument("--k", type=int, default=3)
    args = parser.parse_args()
    if args.question and not args.live:
        parser.error("stored filters only fit the default questions; add --live")

    collection = build_collection()
    # In an app this comes from the signed-in user's session, never from the question.
    access = {"audience": "public"}

    for question in [args.question] if args.question else STORED:
        query = plan_query(question) if args.live else STORED[question]
        hits, where, dropped = filtered_search(collection, query, access, args.k)
        print(f"\n{question}")
        show("Vector search, access filter only:", search(collection, question, access, args.k))
        print(f"  Search text: {query.search_text}\n  Filter:      {where}")
        if dropped:
            print(f"  No exact match. Dropped: {', '.join(dropped)}")
        show("Filtered search:", hits)


if __name__ == "__main__":
    main()
