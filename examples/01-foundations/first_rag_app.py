"""A complete, minimal RAG app for the Practical RAG Guide (Part 1).

Indexes a tiny handbook in an in-memory Chroma collection, retrieves the
passages closest to a question, and asks an OpenAI model to answer from them
with citations.

    pip install -r examples/requirements.txt
    export OPENAI_API_KEY=...
    python examples/01-foundations/first_rag_app.py "How long do I have to return a tent?"
"""

import os
import sys

import chromadb
from openai import OpenAI

MODEL = os.environ.get("OPENAI_MODEL", "gpt-6-luna")
TOP_K = 3

# 1. Documents. In a real app these come from files (see Part 2).
HANDBOOK = [
    ("returns", "Returns policy", "Unused gear can be returned within 30 days with a receipt. "
     "Tents and sleeping bags that have been used outdoors can't be returned, only repaired."),
    ("repairs", "Repairs", "We repair any tent or backpack bought from us for free during the first "
     "two years. After that, repairs are charged at cost. Book a repair at the service desk."),
    ("shipping", "Shipping", "Orders over 80 euros ship free within the EU and arrive in 3 to 5 "
     "working days. Express delivery costs 12 euros and arrives the next working day."),
    ("membership", "Trail Club membership", "Trail Club members get 10% off full-price items and "
     "early access to the spring sale. Membership is free and starts the day you sign up."),
    ("rental", "Gear rental", "Tents, stoves and packs can be rented by the weekend. A refundable "
     "deposit of 50 euros per item is taken when you collect the gear."),
]


def build_index():
    """2. Embed every document and store it in an in-memory vector collection."""
    client = chromadb.EphemeralClient()
    collection = client.get_or_create_collection(
        "handbook", configuration={"hnsw": {"space": "cosine"}}
    )
    collection.add(
        ids=[doc_id for doc_id, _, _ in HANDBOOK],
        documents=[text for _, _, text in HANDBOOK],
        metadatas=[{"title": title} for _, title, _ in HANDBOOK],
    )
    return collection


def retrieve(collection, question, k=TOP_K):
    """3. Find the k passages whose embeddings are closest to the question's."""
    result = collection.query(query_texts=[question], n_results=k)
    return [
        {"title": meta["title"], "text": text, "distance": dist}
        for text, meta, dist in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        )
    ]


def build_prompt(question, passages):
    """4. Put the numbered passages and the question into one prompt."""
    sources = "\n\n".join(
        f"[{i}] {p['title']}:\n{p['text']}" for i, p in enumerate(passages, start=1)
    )
    return f"Sources:\n{sources}\n\nQuestion: {question}"


INSTRUCTIONS = (
    "You answer questions about an outdoor shop's policies. Use only the numbered "
    "sources you are given. Cite them like [1]. If the sources don't contain the "
    "answer, say you don't know."
)


def answer(question, passages):
    """5. Ask the model to answer from the sources only."""
    client = OpenAI()  # reads OPENAI_API_KEY from the environment
    response = client.responses.create(
        model=MODEL, instructions=INSTRUCTIONS, input=build_prompt(question, passages)
    )
    return response.output_text


def main():
    question = " ".join(sys.argv[1:]) or "How long do I have to return a tent?"
    collection = build_index()
    passages = retrieve(collection, question)

    print(f"Question: {question}\n\nRetrieved:")
    for i, p in enumerate(passages, start=1):
        print(f"  [{i}] {p['title']} (cosine distance {p['distance']:.3f})")
    print(f"\nAnswer ({MODEL}):\n{answer(question, passages)}")


if __name__ == "__main__":
    main()
