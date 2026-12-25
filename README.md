# Practical RAG Guide

[![Build](https://github.com/ashcorbin/practical-rag-guide/actions/workflows/ci.yml/badge.svg)](https://github.com/ashcorbin/practical-rag-guide/actions/workflows/ci.yml)
[![Deploy to GitHub Pages](https://github.com/ashcorbin/practical-rag-guide/actions/workflows/deploy.yml/badge.svg)](https://github.com/ashcorbin/practical-rag-guide/actions/workflows/deploy.yml)

A hands-on guide to building, improving and running Retrieval Augmented Generation (RAG) systems: a language model
that answers from your own documents by searching them first. Every hands-on chapter comes with a Python script
you can run.

**Read it online: https://ashcorbin.github.io/practical-rag-guide/**

![A chapter of the guide in dark mode: the sidebar lists the four parts, the page shows its place in Part 3 with a progress bar and reading time, a "What you'll learn" box, and an "On this page" outline on the right.](docs/screenshots/chapter-dark.png)

## What's inside

| Part | Pages | What it covers |
| --- | --- | --- |
| [1. Foundations](https://ashcorbin.github.io/practical-rag-guide/guide/01-foundations/what-is-rag/) | 6 | What RAG is and when not to use it, how models use context, embeddings, vector databases, and a first working app in under 100 lines. |
| [2. Building the pipeline](https://ashcorbin.github.io/practical-rag-guide/guide/02-pipeline/loading-documents/) | 9 | Loading documents, chunking, choosing an embedding model, indexing with metadata, retrieval basics, prompting, citations and chat history. |
| [3. Advanced retrieval](https://ashcorbin.github.io/practical-rag-guide/guide/03-advanced/query-rewriting/) | 10 | Query rewriting and HyDE, hybrid search, reranking, metadata filtering, small-to-big retrieval, hierarchical indexes, routing, context ordering and agentic retrieval. |
| [4. Evaluation and operations](https://ashcorbin.github.io/practical-rag-guide/guide/04-operations/evaluating-retrieval/) | 8 | Measuring retrieval and answers, building a test set, tracing, cost and latency, security, and a production checklist. |

Also: a [glossary](https://ashcorbin.github.io/practical-rag-guide/reference/glossary/), a one-page
[cheat sheet](https://ashcorbin.github.io/practical-rag-guide/reference/cheat-sheet/) and
[further reading](https://ashcorbin.github.io/practical-rag-guide/reference/further-reading/) with links to official
docs and papers.

Each page starts with what you'll learn and ends with key takeaways. Diagrams are drawn in the page, can be enlarged,
and have written descriptions for screen readers.

![The "Try it" section of the chunking chapter in light mode: numbered steps with the install and run commands in terminal frames, followed by the example script with its file path as the title.](docs/screenshots/run-the-example-light.png)

## Run the examples

The scripts live in [`examples/`](examples/), one folder per part. Each one is also shown in full on its guide page.
You need Python 3.12 or newer.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r examples/requirements.txt
python examples/02-pipeline/chunking.py --no-semantic
```

Every library version is pinned in [`examples/requirements.txt`](examples/requirements.txt). Some scripts download a
small open-source model from the Hugging Face Hub the first time they run. Scripts that call a hosted model read the
key from the `OPENAI_API_KEY` environment variable. Never put a key in the code.

| Script | Chapter | Without an API key |
| --- | --- | --- |
| `01-foundations/embeddings_similarity.py` | Embeddings explained | Yes |
| `01-foundations/first_rag_app.py` | Your first RAG app | No, needs `OPENAI_API_KEY` |
| `02-pipeline/load_documents.py` | Loading documents | Yes |
| `02-pipeline/chunking.py` | Chunking strategies | Yes |
| `02-pipeline/index_documents.py` | Indexing into a vector store | Yes |
| `02-pipeline/retrieval_basics.py` | Retrieval basics | Yes |
| `02-pipeline/citations.py` | Answers with citations | Yes, with stored answers; `--live` calls a model |
| `02-pipeline/conversational_rag.py` | Conversational RAG | Yes, offline mode; `--live` calls a model |
| `03-advanced/query_transforms.py` | Query rewriting, expansion and HyDE | Yes, with stored rewrites; `--live` calls a model |
| `03-advanced/hybrid_search.py` | Hybrid search | Yes |
| `03-advanced/rerank.py` | Reranking with cross-encoders | Yes |
| `03-advanced/self_query.py` | Metadata filtering and self-querying | Yes, with stored model output; `--live` calls a model |
| `03-advanced/small_to_big.py` | Small-to-big retrieval | Yes |
| `03-advanced/query_routing.py` | Query routing | Yes; `--live` adds a model router |
| `04-operations/evaluate_retrieval.py` | Evaluating retrieval | Yes |
| `04-operations/evaluate_answers.py` | Evaluating answers | `calibrate` yes; `calibrate --live` and `run` call a model |
| `04-operations/build_testset.py` | Building a test set | `check` and `export` yes; `generate` calls a model |
| `04-operations/trace_rag.py` | Observability and tracing | Yes; `--live` calls a model |
| `04-operations/cost_latency.py` | Cost and latency | `estimate` and `cache` yes; `measure` calls a model |
| `04-operations/secure_rag.py` | Security | `demo` yes; `attack` calls a model |

The comment at the top of each script lists its commands and options.

CI lints the examples with [Ruff](https://docs.astral.sh/ruff/) using the rules in [`ruff.toml`](ruff.toml). Run
`ruff check examples` before you push, and `ruff check examples --fix` to apply the automatic fixes.

## Work on the site

The site is built with [Astro Starlight](https://starlight.astro.build/) and deployed to GitHub Pages on every push to
`main`. You need Node.js 22.12 or newer.

```bash
npm ci
npm run dev       # local server with live reload
npm run build     # production build into dist/, what CI runs; fails on a broken internal link
npm run preview   # serve the production build (search and the 404 page only work here)
npm run format    # format code and config files with Prettier (CI runs format:check)
```

```text
src/content/docs/    guide pages (Markdown and MDX), one folder per part, plus reference/
src/components/      overrides of Starlight components and small page components
src/styles/          theme, code blocks, mobile, print and accessibility styles
src/pages/og/        social preview images, one per page, drawn at build time
src/pages/llms.txt.ts  the /llms.txt index of the guide for language models and agents
src/pages/[...slug]/index.md.ts  a plain Markdown copy of each page, at its URL plus index.md
examples/            the runnable Python scripts and their pinned requirements
```

[Dependabot](.github/dependabot.yml) opens update PRs every Monday for the npm packages, the pinned Python
libraries in `examples/` and the GitHub Actions. Minor and patch updates come grouped, one PR per ecosystem.

To report a problem or send a fix, see [CONTRIBUTING.md](CONTRIBUTING.md). Planned work is listed in
[ROADMAP.md](ROADMAP.md), one pull request per item. All prose, code and diagrams in the guide are original.
