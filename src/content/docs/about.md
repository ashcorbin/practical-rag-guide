---
title: About this guide
description: What this guide covers and how to use it.
---

Retrieval Augmented Generation (RAG) lets a language model answer from your own documents
instead of only from what it memorized in training. This guide walks through building that
kind of system step by step: loading and chunking documents, embedding and indexing them,
retrieving the right context, and checking that the answers hold up.

Every chapter pairs a short explanation with code you can run, and each part ends with
a summary you can come back to later. If you meet a term you don't know, look it up in the
[glossary](/practical-rag-guide/reference/glossary/).

## How it's organized

- **Foundations:** what RAG is, how embeddings and vector databases work, and a first working app.
- **Building the pipeline:** each stage from raw documents to a cited answer.
- **Advanced retrieval:** techniques for when simple similarity search isn't enough.
- **Evaluation and operations:** measuring quality, tracing, cost, and running it in production.

## Reading the code

Code blocks follow a few conventions, so you can tell at a glance what you're looking at:

- **A title on a tab** names the file the code comes from, like `examples/02-pipeline/chunking.py`, or the library
  version a snippet was checked against.
- **A terminal window** (three dots, no tab) holds commands to type, or the output a script prints.
- **A highlighted line** is the one the surrounding text is talking about. Everything else is there for context.

For example, these are commands to run:

```bash
pip install -r examples/requirements.txt
python examples/01-foundations/first_rag_app.py
```

And this snippet is about one line, the call that keeps only close matches:

```python title="Keep only close matches" {3}
def close_matches(hits, limit=0.35):
    # hits: (chunk, distance) pairs, smallest distance first
    return [chunk for chunk, distance in hits if distance <= limit]
```

## The big picture

```mermaid
flowchart LR
  accTitle: The RAG pipeline in one line
  accDescr: Your documents are chunked, embedded and stored in a vector store. A question triggers retrieval from that store; the retrieved chunks go into a prompt, the LLM reads it and returns a grounded answer.
  D[Your documents] --> C[Chunk] --> E[Embed] --> V[(Vector store)]
  Q[Question] --> R[Retrieve]
  V --> R --> P[Prompt with context] --> L[LLM] --> A[Grounded answer]
```
