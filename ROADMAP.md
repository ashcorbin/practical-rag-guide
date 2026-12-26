# Roadmap

One unchecked item = one pull request. Daily runs take the first unchecked items in order
and tick the box in the same PR. The next PR adds the previous PR number, e.g. `- [x] ... (#12)`.
If an item turns out too big, split it: tick the part you shipped and add the rest as a new item right below.

Content pages go in `src/content/docs/guide/<part>/`, runnable code in `examples/<part>/`.

## Phase 0: Setup for content
- [x] Mermaid diagram support, sidebar groups for the four parts, and an `examples/` folder with README and `requirements.txt` (#1)

## Part 1: Foundations (`guide/01-foundations`)
- [x] What RAG is, the problem it solves, and when not to use it (#3)
- [x] How LLMs use context: context windows, hallucination, and why grounding helps (#4)
- [x] Embeddings explained, with a small runnable similarity demo (#5)
- [x] Vector databases: how they work and how the main options compare (table) (#6)
- [x] Your first RAG app end to end in under 100 lines (with example) (#7)
- [x] Part 1 summary page and diagram of the full RAG flow (#8)

## Part 2: Building the pipeline (`guide/02-pipeline`)
- [x] Loading documents: PDF, HTML, Markdown, and messy real-world files (with example) (#9)
- [x] Chunking strategies: fixed, recursive, semantic, and how to choose (with example) (#10)
- [x] Choosing an embedding model: quality, size, cost, multilingual (#11)
- [x] Indexing into a vector store, with metadata (with example) (#12)
- [x] Retrieval basics: top-k, similarity thresholds, MMR (with example) (#13)
- [x] Prompting with retrieved context: templates that keep answers grounded (#14)
- [x] Answers with citations back to the source chunks (with example) (#15)
- [x] Conversational RAG: follow-up questions and chat history (with example) (#16)
- [x] Part 2 summary page and pipeline diagram (#17)

## Part 3: Advanced retrieval (`guide/03-advanced`)
- [x] Query rewriting, expansion and HyDE (with example) (#18)
- [x] Hybrid search: keyword (BM25) plus vector (with example) (#19)
- [x] Reranking with cross-encoders (with example) (#20)
- [x] Metadata filtering and self-querying retrieval (with example) (#21)
- [x] Small-to-big retrieval: sentence window and parent documents (with example) (#22)
- [x] Summary and hierarchical indexes for long documents (#23)
- [x] Query routing across multiple indexes (with example) (#24)
- [x] Lost in the middle: ordering and trimming context (#25)
- [x] Multi-step and agentic retrieval (#26)
- [x] Part 3 summary page and a "which technique when" decision chart (#27)

## Part 4: Evaluation and operations (`guide/04-operations`)
- [x] Evaluating retrieval: recall@k, MRR, hit rate (with example) (#28)
- [x] Evaluating answers: faithfulness, relevance, LLM-as-judge (with example) (#29)
- [x] Building a test set from your own documents (with example) (#30)
- [x] Observability and tracing for RAG apps (#31)
- [x] Cost and latency: caching, batching, model choice (#32)
- [x] Security: prompt injection through documents, access control, PII (#33)
- [x] Production checklist (#34)
- [x] Part 4 summary page (#35)

## Reference
- [x] Glossary, with links from first use in each chapter (#36)
- [x] One-page cheat sheet (#37)
- [x] Further reading page with links to official docs and papers (#38)

## Reading experience
- [x] "What you'll learn" and "Key takeaways" blocks across Part 1 (#39)
- [x] Same for Part 2 (#40)
- [x] Same for Part 3 (#41)
- [x] Same for Part 4 (#42)
- [x] Tabs showing LangChain and LlamaIndex versions side by side where both help (#43)
- [x] Click-to-zoom for diagrams and images (#44)
- [x] Reading time on each guide page (#45)
- [x] Prev/next and "Part N of 4" progress indicator on guide pages (#46)
- [x] Descriptive alt text and figure captions everywhere (#47)
- [x] Mobile pass: wide tables and code scroll instead of overflow (#48)
- [x] Print stylesheet so a chapter prints cleanly (#49)
- [x] Accessibility pass: heading order, contrast, link text (#50)

## Look and feel
- [x] Landing page: feature cards, the four parts as cards, a hero diagram (#51)
- [x] Custom theme: accent color, typography (Inter + JetBrains Mono), tuned dark mode (#52)
- [x] Logo and favicon (#53)
- [x] Code block styling: titles, line highlights, terminal frames (#54)
- [x] Custom 404 page (#55)
- [x] Social preview (Open Graph) images per page (#56)

## Project quality
- [x] README: live link, screenshots, what's inside, how to run the examples (#57)
- [x] Link checking in CI (#58)
- [x] Prettier config and format check in CI (#59)
- [x] Python lint (ruff) for `examples/` in CI (#60)
- [x] Dependabot for npm, pip and GitHub Actions (#61)
- [x] CONTRIBUTING.md and issue templates (#66)
- [x] `llms.txt` for the site (#67)
- [x] Markdown versions of each page (`.md` URLs) for agents, linked from `llms.txt` and from each page with `rel="alternate"` (#69)
- [x] Search tuning: page weights and excluded pages (#68)
- [x] Changelog page (#70)
- [x] Performance pass: image sizes and formats, Lighthouse fixes (#71)
- [x] Final consistency pass: terminology, code style, cross-links
