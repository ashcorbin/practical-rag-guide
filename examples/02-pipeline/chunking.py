"""Chunking strategies demo for the Practical RAG Guide (Part 2).

Splits the same document three ways (fixed-size, recursive and semantic) and
prints the chunks so you can compare where each strategy cuts.

    pip install -r examples/requirements.txt
    python examples/02-pipeline/chunking.py              # all three strategies
    python examples/02-pipeline/chunking.py --no-semantic  # skip the model download
"""

from __future__ import annotations

import re
import sys
from collections.abc import Callable
from pathlib import Path

import numpy as np

SAMPLE = Path(__file__).parent / "sample-docs" / "trail-guide.md"


# ---------- 1. fixed-size ----------

def fixed_chunks(text: str, size: int = 400, overlap: int = 50) -> list[str]:
    """Cut every `size` characters, repeating `overlap` characters between chunks."""
    step = size - overlap
    return [text[start:start + size] for start in range(0, max(len(text) - overlap, 1), step)]


# ---------- 2. recursive ----------

# (where to cut, what to put back when gluing pieces together), biggest boundary first
SEPARATORS = [
    (r"\n(?=#{1,3} )", "\n"),   # before a Markdown heading
    (r"\n\n+", "\n\n"),         # between paragraphs
    (r"\n", "\n"),              # between lines
    (r"(?<=[.!?]) +", " "),     # between sentences
    (r" +", " "),               # between words
]


def recursive_chunks(text: str, size: int = 400, min_size: int = 100) -> list[str]:
    """Recursive splitting, then fold tiny leftovers (often a lone heading) into
    the chunk that follows them, as long as the result still fits."""
    chunks = _split(text, size, SEPARATORS)
    merged: list[str] = []
    for chunk in chunks:
        if merged and len(merged[-1]) < min_size and len(merged[-1]) + 2 + len(chunk) <= size:
            merged[-1] = f"{merged[-1]}\n\n{chunk}"
        else:
            merged.append(chunk)
    return merged


def _split(text: str, size: int, separators) -> list[str]:
    """Split on the biggest boundary that occurs, recurse into pieces that are still
    too big, then glue neighbouring small pieces back together up to `size`."""
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []
    if not separators:  # no boundary left: fall back to a hard cut
        return fixed_chunks(text, size, overlap=0)

    (pattern, joiner), rest = separators[0], separators[1:]
    pieces = [p.strip() for p in re.split(pattern, text) if p.strip()]
    if len(pieces) == 1:  # this boundary doesn't occur here: try the next one
        return _split(text, size, rest)

    chunks: list[str] = []
    current = ""
    for piece in pieces:
        candidate = f"{current}{joiner}{piece}" if current else piece
        if len(candidate) <= size:
            current = candidate
            continue
        if current:
            chunks.append(current)
        if len(piece) > size:  # too big on its own: split it with smaller boundaries
            chunks.extend(_split(piece, size, rest))
            current = ""
        else:
            current = piece
    if current:
        chunks.append(current)
    return chunks


# ---------- 3. semantic ----------

def split_sentences(text: str) -> list[str]:
    """A simple sentence splitter: break after . ! or ? and at blank lines."""
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", text)
    return [p.strip() for p in parts if p.strip()]


def semantic_chunks(text: str, embed: Callable[[list[str]], np.ndarray],
                    percentile: float = 80, max_size: int = 800) -> list[str]:
    """Start a new chunk where the meaning shifts: where the cosine distance between
    neighbouring sentences is in the top (100 - percentile)% of all distances."""
    sentences = split_sentences(text)
    if len(sentences) < 3:
        return [" ".join(sentences)]
    vectors = embed(sentences)
    vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    distances = 1 - np.sum(vectors[:-1] * vectors[1:], axis=1)  # sentence i vs i + 1
    threshold = np.percentile(distances, percentile)

    chunks, current = [], [sentences[0]]
    for sentence, distance in zip(sentences[1:], distances):
        too_long = sum(len(s) + 1 for s in current) + len(sentence) > max_size
        if distance > threshold or too_long:
            chunks.append(" ".join(current))
            current = []
        current.append(sentence)
    chunks.append(" ".join(current))
    return chunks


def sentence_transformer_embedder(model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    from sentence_transformers import SentenceTransformer  # imported here: optional, heavy

    model = SentenceTransformer(model_name)
    return lambda sentences: model.encode(sentences)


# ---------- compare ----------

def show(name: str, chunks: list[str]) -> None:
    sizes = [len(c) for c in chunks]
    print(f"\n=== {name}: {len(chunks)} chunks, {min(sizes)}-{max(sizes)} characters ===")
    for i, chunk in enumerate(chunks, start=1):
        start, end = chunk[:60].replace("\n", " "), chunk[-40:].replace("\n", " ")
        print(f"[{i:>2}] {len(chunk):>4} chars | {start} ... {end}")


def main() -> None:
    text = SAMPLE.read_text(encoding="utf-8")
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL).strip()  # drop front matter

    show("Fixed size (400, overlap 50)", fixed_chunks(text))
    show("Recursive (max 400)", recursive_chunks(text))
    if "--no-semantic" not in sys.argv:
        show("Semantic (80th percentile)", semantic_chunks(text, sentence_transformer_embedder()))


if __name__ == "__main__":
    main()
