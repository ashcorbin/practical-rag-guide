"""Small-to-big retrieval for the Practical RAG Guide (Part 3).

Finds single sentences, then gives the model more than it matched on: the sentences around
each hit (sentence window) or the whole section it came from (parent document). Compares
both with using sections or sentences alone, by size and by which facts needed for the
answer made it into the context. Runs locally, no API key needed.

    pip install -r examples/requirements.txt
    python examples/03-advanced/small_to_big.py
    python examples/03-advanced/small_to_big.py --window 2 --show
    python examples/03-advanced/small_to_big.py "When do I have to bring a tent back?" --show
"""

from __future__ import annotations

import argparse
import re

# The parents: sections of a help centre. In a real pipeline these come from your chunker.
SECTIONS = {
    "rental-cancel": "Rentals can be cancelled online or by phone. Up to 48 hours before pickup "
                     "this is free of charge. After that, we keep the deposit. The only exception "
                     "is an official weather warning for the area you planned to visit. In that "
                     "case we refund it in full, even on the day itself.",
    "rental-return": "Bring rented gear back by 18:00 on the last day. Late returns cost 15 euros "
                     "per item and day. Shake out sand and let the tent dry before you pack it. "
                     "We charge a cleaning fee of 20 euros for gear that comes back wet.",
    "rental-pickup": "Rented gear can be picked up from 10:00 on the first day. Bring an ID and a "
                     "bank card. We take a deposit of 50 euros per item. Staff will show you how "
                     "to pitch the tent if you ask.",
    "stove-fuel": "Our stoves use screw-on gas canisters. One 230 g canister boils about 12 litres "
                  "of water. In cold weather, expect around a third less. Keep the canister in "
                  "your sleeping bag overnight so it's warm in the morning.",
    "stove-safety": "Never use a stove in a closed tent. Burning gas produces carbon monoxide, "
                    "which you can't see or smell. Check the seal before every trip. Replace it if "
                    "it has cracks.",
    "tent-repair": "Small holes in the flysheet can be fixed with repair tape. Clean the area and "
                   "let it dry first. Round the corners of the patch so it doesn't peel. For tears "
                   "longer than 10 cm, bring the tent to our workshop.",
}

# Each question is listed with the facts a complete answer needs, as they appear in the text.
QUESTIONS = {
    "Do I get my deposit back if I cancel my rental?": [
        "48 hours", "we keep the deposit", "weather warning", "refund it in full"],
    "How much water can I boil with one gas canister?": ["12 litres"],
}


def split_sentences(text: str) -> list[str]:
    return re.split(r"(?<=[.!?])\s+", text.strip())


SENTENCES = {section: split_sentences(text) for section, text in SECTIONS.items()}


def build_collections():
    """One index of sections, one of sentences. Each sentence knows its section and position."""
    import chromadb
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

    client = chromadb.EphemeralClient()
    options = {"configuration": {"hnsw": {"space": "cosine"}},
               "embedding_function": DefaultEmbeddingFunction()}
    sections = client.get_or_create_collection("sections", **options)
    sections.upsert(ids=list(SECTIONS), documents=list(SECTIONS.values()))

    children = [(section, position, sentence) for section, sentences in SENTENCES.items()
                for position, sentence in enumerate(sentences)]
    sentences = client.get_or_create_collection("sentences", **options)
    sentences.upsert(
        ids=[f"{section}#{position}" for section, position, _ in children],
        documents=[sentence for _, _, sentence in children],
        metadatas=[{"section": section, "position": position} for section, position, _ in children],
    )
    return sections, sentences


def find_sentences(collection, question: str, n: int) -> list[tuple[str, int]]:
    """The closest sentences as (section, position), best first."""
    metadatas = collection.query(query_texts=[question], n_results=n)["metadatas"][0]
    return [(meta["section"], meta["position"]) for meta in metadatas]


def expand_to_windows(hits: list[tuple[str, int]], window: int) -> list[str]:
    """Add neighbours on both sides. Windows that touch or overlap become one passage, so no
    sentence is sent twice. A window never runs into the next section."""
    wanted: dict[str, set[int]] = {}  # a dict keeps sections in order of their best hit
    for section, position in hits:
        last = len(SENTENCES[section]) - 1
        wanted.setdefault(section, set()).update(
            range(max(0, position - window), min(last, position + window) + 1))

    passages = []
    for section, positions in wanted.items():
        run: list[int] = []
        for position in sorted(positions):
            if run and position != run[-1] + 1:  # a gap: close the passage, start a new one
                passages.append(" ".join(SENTENCES[section][i] for i in run))
                run = []
            run.append(position)
        passages.append(" ".join(SENTENCES[section][i] for i in run))
    return passages


def expand_to_parents(hits: list[tuple[str, int]], max_parents: int) -> list[str]:
    """Replace sentences by their section, each section once, in order of its best hit."""
    parents = list(dict.fromkeys(section for section, _ in hits))
    return [SECTIONS[section] for section in parents[:max_parents]]


def report(name: str, passages: list[str], facts: list[str], show: bool) -> None:
    context = "\n".join(passages)
    line = f"  {name:<30} {len(passages)} passages, {len(context.split()):>3} words"
    if facts:
        missing = [fact for fact in facts if fact not in context]
        line += f", {len(facts) - len(missing)}/{len(facts)} facts"
        line += f"  missing: {', '.join(missing)}" if missing else ""
    print(line)
    if show:
        print("".join(f"      | {passage}\n" for passage in passages))


def main() -> None:
    parser = argparse.ArgumentParser(description="Search small units, return bigger ones.")
    parser.add_argument("question", nargs="?", help="your own question instead of the defaults")
    parser.add_argument("--sentences", type=int, default=3, help="sentences to retrieve")
    parser.add_argument("--window", type=int, default=1, help="neighbours added on each side")
    parser.add_argument("--parents", type=int, default=2, help="most sections to return")
    parser.add_argument("--show", action="store_true", help="print the passages themselves")
    args = parser.parse_args()

    sections, sentences = build_collections()
    for question in [args.question] if args.question else QUESTIONS:
        facts = QUESTIONS.get(question, [])
        hits = find_sentences(sentences, question, args.sentences)
        direct = sections.query(query_texts=[question], n_results=args.parents)["documents"][0]

        print(f"\n{question}")
        print(f"  Matched sentences: {', '.join(f'{s}#{p}' for s, p in hits)}")
        report("Sentences only", [SENTENCES[s][p] for s, p in hits], facts, args.show)
        report(f"Sentence window (+/- {args.window})",
               expand_to_windows(hits, args.window), facts, args.show)
        report("Parent sections", expand_to_parents(hits, args.parents), facts, args.show)
        report("Sections searched directly", direct, facts, args.show)


if __name__ == "__main__":
    main()
