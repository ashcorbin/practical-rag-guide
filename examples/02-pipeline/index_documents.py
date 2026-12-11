"""Indexing demo for the Practical RAG Guide (Part 2).

Loads a folder of documents, splits them into chunks, and stores the chunks in a
persistent Chroma collection with metadata. Re-running it only re-embeds
documents that changed, and removes chunks for documents that were deleted.

    pip install -r examples/requirements.txt
    python examples/02-pipeline/index_documents.py                  # bundled samples
    python examples/02-pipeline/index_documents.py path/to/folder
    python examples/02-pipeline/index_documents.py --reset          # start from empty
"""

from __future__ import annotations

import argparse
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

import chromadb

# The two earlier Part 2 examples live next to this file.
from chunking import recursive_chunks
from load_documents import Document, load_directory

HERE = Path(__file__).parent
COLLECTION = "trail-shop-docs"
# Chroma embeds with this small local model unless you pass another embedding
# function. Recorded on the collection so you always know what built the index.
EMBEDDING_MODEL = "all-MiniLM-L6-v2 (Chroma default)"
CHUNK_SIZE = 400
HEADING = re.compile(r"^#{1,6} +(.+)$", re.MULTILINE)
LEADING_HEADINGS = re.compile(r"(?:#{1,6} +[^\n]+\n*)+")


def open_collection(db_path: Path, reset: bool = False, **collection_options):
    """Open (or create) the collection in a folder on disk, so it survives restarts."""
    client = chromadb.PersistentClient(path=str(db_path))
    if reset and COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)
    collection = client.get_or_create_collection(
        COLLECTION,
        configuration={"hnsw": {"space": "cosine"}},
        metadata={"embedding_model": EMBEDDING_MODEL, "chunk_size": CHUNK_SIZE},
        **collection_options,
    )
    return client, collection


def document_id(doc: Document, root: Path) -> str:
    """A stable name for one source document: its path inside the folder, plus the page."""
    doc_id = Path(doc.metadata["source"]).resolve().relative_to(root.resolve()).as_posix()
    if "page" in doc.metadata:
        doc_id += f":p{doc.metadata['page']}"
    return doc_id


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def chunk_records(doc: Document, doc_id: str) -> list[tuple[str, str, dict]]:
    """Split one document and build (id, text, metadata) for every chunk."""
    chunks = recursive_chunks(doc.text, size=CHUNK_SIZE)
    doc_hash = fingerprint(doc.text)
    indexed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    section = doc.metadata.get("title", "")
    records = []
    for i, chunk in enumerate(chunks):
        leading = LEADING_HEADINGS.match(chunk)  # a chunk that opens with headings
        if leading:                               # belongs to the last of them
            section = HEADING.findall(leading.group(0))[-1].strip()
        metadata = {
            # copied from the document: where it came from
            "doc_id": doc_id,
            "source": doc.metadata["source"],
            "title": doc.metadata.get("title", ""),
            "type": doc.metadata.get("type", ""),
            # about this chunk: where it sits in the document
            "section": section,
            "chunk_index": i,
            "chunk_count": len(chunks),
            # for keeping the index up to date
            "doc_hash": doc_hash,
            "indexed_at": indexed_at,
        }
        if "page" in doc.metadata:
            metadata["page"] = doc.metadata["page"]
        records.append((f"{doc_id}#{i}", chunk, metadata))
        headings = HEADING.findall(chunk)  # carry the latest heading into later chunks
        if headings:
            section = headings[-1].strip()
    return records


def stored_hashes(collection) -> dict[str, str]:
    """doc_id -> doc_hash for everything already in the index."""
    hashes, offset, page_size = {}, 0, 1000
    while True:
        batch = collection.get(include=["metadatas"], limit=page_size, offset=offset)
        for meta in batch["metadatas"]:
            hashes[meta["doc_id"]] = meta["doc_hash"]
        if len(batch["ids"]) < page_size:
            return hashes
        offset += page_size


def index_folder(folder: Path, collection, max_batch: int) -> dict[str, int]:
    docs = load_directory(folder)
    before = stored_hashes(collection)
    stats = {"added": 0, "updated": 0, "unchanged": 0, "removed": 0, "chunks": 0}

    seen = set()
    for doc in docs:
        doc_id = document_id(doc, folder)
        seen.add(doc_id)
        if before.get(doc_id) == fingerprint(doc.text):
            stats["unchanged"] += 1
            continue
        if doc_id in before:  # changed: drop all its old chunks first, since the count may differ
            collection.delete(where={"doc_id": doc_id})
            stats["updated"] += 1
        else:
            stats["added"] += 1
        records = chunk_records(doc, doc_id)
        for start in range(0, len(records), max_batch):  # stay under Chroma's batch limit
            ids, texts, metas = zip(*records[start:start + max_batch])
            collection.add(ids=list(ids), documents=list(texts), metadatas=list(metas))
        stats["chunks"] += len(records)

    for doc_id in before.keys() - seen:  # the file is gone, so its chunks must go too
        collection.delete(where={"doc_id": doc_id})
        stats["removed"] += 1
    return stats


def demo_query(collection, question: str, where: dict | None = None) -> None:
    result = collection.query(query_texts=[question], n_results=3, where=where)
    label = f" where {where}" if where else ""
    print(f"\nQ: {question}{label}")
    for meta, distance in zip(result["metadatas"][0], result["distances"][0]):
        print(f"  {distance:.3f}  {meta['doc_id']} #{meta['chunk_index']}  [{meta['section']}]")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", nargs="?", type=Path, default=HERE / "sample-docs")
    parser.add_argument("--db", type=Path, default=HERE / ".chroma", help="where the index is stored")
    parser.add_argument("--reset", action="store_true", help="delete the collection and rebuild it")
    args = parser.parse_args()

    client, collection = open_collection(args.db, reset=args.reset)
    print(f"Indexing {args.folder} into {args.db} (collection '{COLLECTION}')")
    stats = index_folder(args.folder, collection, client.get_max_batch_size())
    print(f"\nDocuments: {stats['added']} added, {stats['updated']} updated, "
          f"{stats['unchanged']} unchanged, {stats['removed']} removed")
    print(f"Chunks embedded this run: {stats['chunks']}. Chunks in the index: {collection.count()}")
    print(f"Collection metadata: {collection.metadata}")

    demo_query(collection, "How much does express delivery cost?")
    demo_query(collection, "Is synthetic or down better for wet trips?")
    # A filter is a hard rule: matching chunks only, however close the others are.
    demo_query(collection, "How much does express delivery cost?", where={"type": "markdown"})


if __name__ == "__main__":
    main()
