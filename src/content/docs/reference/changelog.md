---
title: Changelog
description: What changed in the guide and the site, day by day, with a link to the pull request behind each change.
tableOfContents:
  maxHeadingLevel: 2
sidebar:
  order: 4
# Mostly chapter titles that link elsewhere; rank it below the chapters themselves.
searchWeight: 0.5
---

This page lists what changed in the guide, newest first. Each line links to the pull request (PR) with the full
details. Dates are in UTC.

The guide isn't released in numbered versions. The live site is rebuilt from the `main` branch after every merged
change, so the site always matches the newest entry.

## December 26, 2026

- **Faster pages:** diagrams are drawn as you scroll near them instead of all at once while the page loads, and
  pages no longer jump when a diagram appears. Social preview images are less than half their old size.
  ([#71](https://github.com/ashcorbin/practical-rag-guide/pull/71))
- **Cross-links:** chapters now link to the chapter that covers a topic when they mention it, for example
  [Vector databases](/practical-rag-guide/guide/01-foundations/vector-databases/) to hybrid search and metadata
  filtering, and the "goes next" cards on the Part 2 and Part 3 summaries to each chapter of the next part.
  ([#72](https://github.com/ashcorbin/practical-rag-guide/pull/72))

## December 25, 2026

- **Reference:** this changelog. ([#70](https://github.com/ashcorbin/practical-rag-guide/pull/70))
- **For agents:** every page now has a plain Markdown copy at its URL plus `index.md`, with the example script it
  shows included in full. `llms.txt` links to these copies, and each page points to its own with
  `rel="alternate"`. ([#69](https://github.com/ashcorbin/practical-rag-guide/pull/69))

## December 24, 2026

- **Search:** results favour the chapters. Repeated text such as the reading time is no longer indexed, the
  landing page is left out, and further reading ranks lower. Searching for "PII" now finds the
  [security chapter](/practical-rag-guide/guide/04-operations/security/).
  ([#68](https://github.com/ashcorbin/practical-rag-guide/pull/68))
- **For agents:** an `llms.txt` index of the guide, one section per part.
  ([#67](https://github.com/ashcorbin/practical-rag-guide/pull/67))
- **Project:** a contributing guide and issue forms for content errors, example code problems, site bugs and
  suggestions.
  ([#66](https://github.com/ashcorbin/practical-rag-guide/pull/66))
- **Project:** weekly Dependabot updates for the site's npm packages, the examples' Python libraries and the CI
  actions. ([#61](https://github.com/ashcorbin/practical-rag-guide/pull/61))
- **Project:** CI lints the Python examples with ruff
  ([#60](https://github.com/ashcorbin/practical-rag-guide/pull/60)) and checks code formatting with Prettier
  ([#59](https://github.com/ashcorbin/practical-rag-guide/pull/59)).

## December 23, 2026

- **Project:** the build fails on a broken internal link or anchor.
  ([#58](https://github.com/ashcorbin/practical-rag-guide/pull/58))
- **Project:** a README with the live link, screenshots, an overview and how to run the examples.
  ([#57](https://github.com/ashcorbin/practical-rag-guide/pull/57))
- **Look and feel:** a preview image for each page when it's shared on social media or in chat.
  ([#56](https://github.com/ashcorbin/practical-rag-guide/pull/56))
- **Look and feel:** a 404 page that suggests where to go next.
  ([#55](https://github.com/ashcorbin/practical-rag-guide/pull/55))
- **Look and feel:** code blocks with titles, highlighted lines and terminal frames.
  ([#54](https://github.com/ashcorbin/practical-rag-guide/pull/54))
- **Look and feel:** a logo and favicon. ([#53](https://github.com/ashcorbin/practical-rag-guide/pull/53))

## December 22, 2026

- **Look and feel:** a custom theme with a teal accent, Inter and JetBrains Mono, and a tuned dark mode.
  ([#52](https://github.com/ashcorbin/practical-rag-guide/pull/52))
- **Look and feel:** a new [landing page](/practical-rag-guide/) with a diagram, feature cards and the four parts.
  ([#51](https://github.com/ashcorbin/practical-rag-guide/pull/51))
- **Reading:** an accessibility pass over heading order, contrast and link text.
  ([#50](https://github.com/ashcorbin/practical-rag-guide/pull/50))
- **Reading:** chapters print cleanly, with every tab shown and link addresses written out.
  ([#49](https://github.com/ashcorbin/practical-rag-guide/pull/49))
- **Reading:** on phones, wide tables and diagrams scroll inside their own box instead of shrinking.
  ([#48](https://github.com/ashcorbin/practical-rag-guide/pull/48))

## December 21, 2026

- **Reading:** every diagram has a caption and a written description for screen readers.
  ([#47](https://github.com/ashcorbin/practical-rag-guide/pull/47))
- **Reading:** a "Part N of 4" progress line, and prev/next links that say when they lead into another part.
  ([#46](https://github.com/ashcorbin/practical-rag-guide/pull/46))
- **Reading:** an estimated reading time on each guide page.
  ([#45](https://github.com/ashcorbin/practical-rag-guide/pull/45))
- **Reading:** click a diagram or image to enlarge it. ([#44](https://github.com/ashcorbin/practical-rag-guide/pull/44))
- **Reading:** LangChain and LlamaIndex versions side by side in tabs. Pick a framework once and every page shows it.
  ([#43](https://github.com/ashcorbin/practical-rag-guide/pull/43))

## December 18, 2026

- **Reading:** a "What you'll learn" box at the start and a "Key takeaways" box at the end of every chapter, in
  Part 1 ([#39](https://github.com/ashcorbin/practical-rag-guide/pull/39)), Part 2
  ([#40](https://github.com/ashcorbin/practical-rag-guide/pull/40)), Part 3
  ([#41](https://github.com/ashcorbin/practical-rag-guide/pull/41)) and Part 4
  ([#42](https://github.com/ashcorbin/practical-rag-guide/pull/42)).
- **Reference:** [Further reading](/practical-rag-guide/reference/further-reading/), the papers and official docs
  behind each part. ([#38](https://github.com/ashcorbin/practical-rag-guide/pull/38))
- **Reference:** a one-page [cheat sheet](/practical-rag-guide/reference/cheat-sheet/).
  ([#37](https://github.com/ashcorbin/practical-rag-guide/pull/37))

## December 17, 2026

- **Reference:** a [glossary](/practical-rag-guide/reference/glossary/), linked from the first use of each term in
  every chapter. ([#36](https://github.com/ashcorbin/practical-rag-guide/pull/36))
- **Part 4 complete:** the [Part 4 summary](/practical-rag-guide/guide/04-operations/summary/), with the
  improvement loop and a table of symptoms and fixes. ([#35](https://github.com/ashcorbin/practical-rag-guide/pull/35))
- **New chapter:** [Production checklist](/practical-rag-guide/guide/04-operations/production-checklist/).
  ([#34](https://github.com/ashcorbin/practical-rag-guide/pull/34))
- **New chapter:** [Security](/practical-rag-guide/guide/04-operations/security/): prompt injection, access control
  and personal data. ([#33](https://github.com/ashcorbin/practical-rag-guide/pull/33))
- **New chapter:** [Cost and latency](/practical-rag-guide/guide/04-operations/cost-and-latency/), with a cost
  calculator and an answer cache. ([#32](https://github.com/ashcorbin/practical-rag-guide/pull/32))
- **New chapter:** [Observability and tracing](/practical-rag-guide/guide/04-operations/observability/), with an
  OpenTelemetry example. ([#31](https://github.com/ashcorbin/practical-rag-guide/pull/31))

## December 16, 2026

- **New chapter:** [Building a test set](/practical-rag-guide/guide/04-operations/building-a-test-set/) from your
  own documents. ([#30](https://github.com/ashcorbin/practical-rag-guide/pull/30))
- **New chapter:** [Evaluating answers](/practical-rag-guide/guide/04-operations/evaluating-answers/), with an LLM
  judge example. ([#29](https://github.com/ashcorbin/practical-rag-guide/pull/29))
- **Part 4 begins:** [Evaluating retrieval](/practical-rag-guide/guide/04-operations/evaluating-retrieval/).
  ([#28](https://github.com/ashcorbin/practical-rag-guide/pull/28))
- **Part 3 complete:** the [Part 3 summary](/practical-rag-guide/guide/03-advanced/summary/), with a "which
  technique when" decision chart. ([#27](https://github.com/ashcorbin/practical-rag-guide/pull/27))
- **New chapter:** [Multi-step and agentic retrieval](/practical-rag-guide/guide/03-advanced/agentic-retrieval/).
  ([#26](https://github.com/ashcorbin/practical-rag-guide/pull/26))
- **New chapter:** [Lost in the middle](/practical-rag-guide/guide/03-advanced/ordering-and-trimming/): ordering
  and trimming context. ([#25](https://github.com/ashcorbin/practical-rag-guide/pull/25))

## December 15, 2026

- **New chapter:** [Query routing](/practical-rag-guide/guide/03-advanced/query-routing/) across multiple indexes.
  ([#24](https://github.com/ashcorbin/practical-rag-guide/pull/24))
- **New chapter:** [Summary and hierarchical indexes](/practical-rag-guide/guide/03-advanced/hierarchical-indexes/).
  ([#23](https://github.com/ashcorbin/practical-rag-guide/pull/23))
- **New chapter:** [Small-to-big retrieval](/practical-rag-guide/guide/03-advanced/small-to-big/).
  ([#22](https://github.com/ashcorbin/practical-rag-guide/pull/22))
- **New chapter:** [Metadata filtering and self-querying](/practical-rag-guide/guide/03-advanced/metadata-filtering/).
  ([#21](https://github.com/ashcorbin/practical-rag-guide/pull/21))
- **New chapter:** [Reranking with cross-encoders](/practical-rag-guide/guide/03-advanced/reranking/).
  ([#20](https://github.com/ashcorbin/practical-rag-guide/pull/20))
- **New chapter:** [Hybrid search](/practical-rag-guide/guide/03-advanced/hybrid-search/), with BM25 and rank
  fusion. ([#19](https://github.com/ashcorbin/practical-rag-guide/pull/19))

## December 14, 2026

- **Part 3 begins:** [Query rewriting, expansion and HyDE](/practical-rag-guide/guide/03-advanced/query-rewriting/).
  ([#18](https://github.com/ashcorbin/practical-rag-guide/pull/18))
- **Part 2 complete:** the [Part 2 summary](/practical-rag-guide/guide/02-pipeline/summary/) and pipeline diagram.
  ([#17](https://github.com/ashcorbin/practical-rag-guide/pull/17))
- **New chapter:** [Conversational RAG](/practical-rag-guide/guide/02-pipeline/conversational-rag/): follow-up
  questions and chat history. ([#16](https://github.com/ashcorbin/practical-rag-guide/pull/16))
- **New chapter:** [Answers with citations](/practical-rag-guide/guide/02-pipeline/citations/).
  ([#15](https://github.com/ashcorbin/practical-rag-guide/pull/15))

## December 11, 2026

- **New chapter:** [Prompting with retrieved context](/practical-rag-guide/guide/02-pipeline/prompting-with-context/).
  ([#14](https://github.com/ashcorbin/practical-rag-guide/pull/14))
- **New chapter:** [Retrieval basics](/practical-rag-guide/guide/02-pipeline/retrieval-basics/): top-k, thresholds
  and MMR. ([#13](https://github.com/ashcorbin/practical-rag-guide/pull/13))
- **New chapter:** [Indexing into a vector store](/practical-rag-guide/guide/02-pipeline/indexing/), with an
  incremental indexer. ([#12](https://github.com/ashcorbin/practical-rag-guide/pull/12))
- **New chapter:** [Choosing an embedding model](/practical-rag-guide/guide/02-pipeline/choosing-an-embedding-model/).
  ([#11](https://github.com/ashcorbin/practical-rag-guide/pull/11))

## December 10, 2026

- **New chapter:** [Chunking strategies](/practical-rag-guide/guide/02-pipeline/chunking/).
  ([#10](https://github.com/ashcorbin/practical-rag-guide/pull/10))
- **Part 2 begins:** [Loading documents](/practical-rag-guide/guide/02-pipeline/loading-documents/): PDF, HTML,
  Markdown and messy real-world files. ([#9](https://github.com/ashcorbin/practical-rag-guide/pull/9))
- **Part 1 complete:** the [Part 1 summary](/practical-rag-guide/guide/01-foundations/summary/) and a diagram of
  the full RAG flow. ([#8](https://github.com/ashcorbin/practical-rag-guide/pull/8))
- **New chapter:** [Your first RAG app](/practical-rag-guide/guide/01-foundations/first-rag-app/), end to end in
  under 100 lines. ([#7](https://github.com/ashcorbin/practical-rag-guide/pull/7))
- **New chapter:** [Vector databases](/practical-rag-guide/guide/01-foundations/vector-databases/), with a table of
  the main options. ([#6](https://github.com/ashcorbin/practical-rag-guide/pull/6))
- **New chapter:** [Embeddings explained](/practical-rag-guide/guide/01-foundations/embeddings/), with a similarity
  demo. ([#5](https://github.com/ashcorbin/practical-rag-guide/pull/5))
- **New chapter:** [How LLMs use context](/practical-rag-guide/guide/01-foundations/how-llms-use-context/).
  ([#4](https://github.com/ashcorbin/practical-rag-guide/pull/4))
- **First chapter:** [What RAG is and when to use it](/practical-rag-guide/guide/01-foundations/what-is-rag/).
  ([#3](https://github.com/ashcorbin/practical-rag-guide/pull/3))
- **Site:** diagram support, a sidebar section per part and an `examples/` folder
  ([#1](https://github.com/ashcorbin/practical-rag-guide/pull/1)), and a fix for the GitHub Pages deploy
  ([#2](https://github.com/ashcorbin/practical-rag-guide/pull/2)).
