---
title: Glossary
description: Short definitions of the terms used in this guide, each with a link to the chapter that explains it.
tableOfContents:
  maxHeadingLevel: 2
sidebar:
  order: 1
---

The main terms of this guide, each explained in a few sentences. Each entry links to the chapter that covers it in detail. In
the chapters, the first use of a term usually links back here.

## A

### Access control

Rules about who may read which document. In RAG, they have to apply in the search, before any text reaches the model. → [Security](/practical-rag-guide/guide/04-operations/security/#access-control)

### Agent

A model that works in a loop: it picks a tool, looks at the result and decides on the next step itself. In RAG, the tool is usually a search. → [Agentic retrieval](/practical-rag-guide/guide/03-advanced/agentic-retrieval/#an-agent)

### ANN search

Approximate nearest-neighbour search. It finds the closest vectors without comparing all of them. That makes it fast, at the price of occasionally missing one. → [Vector databases](/practical-rag-guide/guide/01-foundations/vector-databases/#how-ann-indexes-work)

### Answer cache

A store of finished answers that are reused when the same question comes again. Everything that can change an answer, such as access rights, has to be part of its key. → [Cost and latency](/practical-rag-guide/guide/04-operations/cost-and-latency/#caching-finished-answers)

## B

### BM25

A formula for ranking texts by shared words. Rare words count more, and long texts get no advantage from their length. → [Hybrid search](/practical-rag-guide/guide/03-advanced/hybrid-search/#how-bm25-scores-a-match)

## C

### Chunk

A piece of a document that is embedded, stored and found as one unit, often a paragraph or two. → [Chunking strategies](/practical-rag-guide/guide/02-pipeline/chunking/)

### Citation

A reference in the answer to the source it came from. The model writes only a short marker like `[1]`, and code turns it into a link. → [Answers with citations](/practical-rag-guide/guide/02-pipeline/citations/)

### Content hash

A fingerprint calculated from a text. If it's the same as last time, the text hasn't changed and doesn't need to be indexed again. → [Indexing](/practical-rag-guide/guide/02-pipeline/indexing/#keeping-the-index-in-sync)

### Context window

The most tokens a model can handle in one request, counting the prompt and the answer. → [How LLMs use context](/practical-rag-guide/guide/01-foundations/how-llms-use-context/#the-context-window)

### Correctness

Whether an answer agrees with the known right answer. Not the same as faithfulness: the source itself may be wrong. → [Evaluating answers](/practical-rag-guide/guide/04-operations/evaluating-answers/#three-questions-about-an-answer)

### Cosine similarity

A number from −1 to 1 for how closely two vectors point in the same direction. With embeddings, it serves as a measure of similar meaning. → [Embeddings](/practical-rag-guide/guide/01-foundations/embeddings/#measuring-similarity)

### Cross-encoder

A model that reads the question and one chunk together and gives a score for how well they match. More accurate than comparing embeddings, but too slow for a whole collection. → [Reranking](/practical-rag-guide/guide/03-advanced/reranking/#two-ways-to-compare-a-question-with-a-chunk)

## D

### Decomposition

Splitting a question into smaller ones that are searched separately. → [Query rewriting](/practical-rag-guide/guide/03-advanced/query-rewriting/#decomposition-one-query-per-sub-question)

### Distractor

A passage that looks relevant but doesn't contain the answer. Distractors can lead a model to a wrong one. → [Ordering and trimming](/practical-rag-guide/guide/03-advanced/ordering-and-trimming/)

## E

### Embedding

A list of numbers that represents the meaning of a text. Texts with similar meaning get similar numbers, so a computer can compare them. → [Embeddings](/practical-rag-guide/guide/01-foundations/embeddings/)

## F

### Faithfulness

Whether everything an answer says is backed by the sources that were sent along. It can be checked without knowing the right answer. → [Evaluating answers](/practical-rag-guide/guide/04-operations/evaluating-answers/#three-questions-about-an-answer)

## G

### Grounding

Giving a model sources and asking it to answer only from them, instead of from what it remembers from training. → [How LLMs use context](/practical-rag-guide/guide/01-foundations/how-llms-use-context/#how-grounding-helps)

## H

### Hallucination

A statement by a model that sounds convincing but has no basis in fact or in the sources. → [How LLMs use context](/practical-rag-guide/guide/01-foundations/how-llms-use-context/#why-models-hallucinate)

### Hit rate@k

The share of test questions with at least one needed fact among the first *k* results. → [Evaluating retrieval](/practical-rag-guide/guide/04-operations/evaluating-retrieval/#three-metrics)

### HNSW

Hierarchical navigable small world, a common type of ANN index. It links each vector to its neighbours, so a search can hop from one to the next towards the closest ones. → [Vector databases](/practical-rag-guide/guide/01-foundations/vector-databases/#how-ann-indexes-work)

### Hybrid search

Keyword search and vector search together, with the two result lists merged into one. It finds exact terms as well as similar meanings. → [Hybrid search](/practical-rag-guide/guide/03-advanced/hybrid-search/)

### HyDE

Hypothetical document embeddings: a model writes a made-up answer, and that text is used for the search. It's often closer to the documents than the question is. → [Query rewriting](/practical-rag-guide/guide/03-advanced/query-rewriting/#hyde-search-with-a-hypothetical-answer)

## I

### Index

The stored, searchable form of your documents. In this guide, it's mostly a collection of chunks with their vectors and metadata. → [Indexing](/practical-rag-guide/guide/02-pipeline/indexing/)

## L

### Latency

The time a user waits. See also *time to first token*. → [Cost and latency](/practical-rag-guide/guide/04-operations/cost-and-latency/#where-the-time-goes)

### LLM

Large language model: a model trained on large amounts of text that writes an answer token by token. Called simply *model* in most chapters. → [How LLMs use context](/practical-rag-guide/guide/01-foundations/how-llms-use-context/)

### LLM judge

A second model that checks answers against fixed rules. Before you trust it, compare its verdicts with your own. → [Evaluating answers](/practical-rag-guide/guide/04-operations/evaluating-answers/#a-model-as-judge)

### Lost in the middle

The tendency of models to overlook facts in the middle of a long prompt more often than those at the start or the end. → [Ordering and trimming](/practical-rag-guide/guide/03-advanced/ordering-and-trimming/#what-lost-in-the-middle-means)

## M

### Masking

Replacing personal data with placeholders such as `[EMAIL_1]` before a text is stored or sent. → [Security](/practical-rag-guide/guide/04-operations/security/#what-masking-can-and-cant-do)

### Metadata

Extra information stored with a chunk, such as its source, date or the groups that may read it. Used for filters and citations. → [Indexing](/practical-rag-guide/guide/02-pipeline/indexing/#metadata-worth-keeping)

### MMR

Maximal marginal relevance: a way to pick results that fit the question but don't repeat each other. → [Retrieval basics](/practical-rag-guide/guide/02-pipeline/retrieval-basics/#mmr-relevant-and-varied)

### MRR

Mean reciprocal rank: 1 divided by the position of the first useful result, averaged over all test questions. The closer to 1, the further up the useful results are. → [Evaluating retrieval](/practical-rag-guide/guide/04-operations/evaluating-retrieval/#three-metrics)

### Multi-hop question

A question that needs several searches, where a later one depends on the result of an earlier one. → [Agentic retrieval](/practical-rag-guide/guide/03-advanced/agentic-retrieval/#questions-that-need-a-second-search)

### Multi-query expansion

Searching with several versions of a question and merging the results. → [Query rewriting](/practical-rag-guide/guide/03-advanced/query-rewriting/#multi-query-expansion)

## O

### OpenTelemetry

An open standard for recording traces, metrics and logs. You can change the tool that displays them without changing your code. → [Observability](/practical-rag-guide/guide/04-operations/observability/#one-standard-opentelemetry)

### Overlap

Text that is repeated at the end of one chunk and the beginning of the next, so that a thought on the border isn't cut in half. → [Chunking strategies](/practical-rag-guide/guide/02-pipeline/chunking/#size-and-overlap)

## P

### Parent document

The larger section that a small chunk belongs to. The search matches the small chunk, and the model gets the parent. → [Small-to-big](/practical-rag-guide/guide/03-advanced/small-to-big/#parent-documents)

### Percentile

The 95th percentile (p95) is the value that 95% of all cases stay below. For waiting times, it shows what the unlucky users experience, which an average hides. → [Observability](/practical-rag-guide/guide/04-operations/observability/#what-to-put-on-a-dashboard)

### Prompt

Everything a model receives in one request: rules, sources, earlier messages and the question. → [Prompting with context](/practical-rag-guide/guide/02-pipeline/prompting-with-context/#the-parts-of-a-rag-prompt)

### Prompt caching

The provider reuses its work on the beginning of a prompt if it's the same as before, and charges less for that part. → [Cost and latency](/practical-rag-guide/guide/04-operations/cost-and-latency/#prompt-caching-at-the-provider)

### Prompt injection

Text that a model follows like an instruction although it was only meant as material, for example a sentence hidden in a document. → [Security](/practical-rag-guide/guide/04-operations/security/#prompt-injection-through-documents)

## Q

### Query rewriting

Turning what the user typed into a better search query, for example by adding the terms your documents use. → [Query rewriting](/practical-rag-guide/guide/03-advanced/query-rewriting/)

## R

### RAG

Retrieval Augmented Generation: find text that fits the question, put it in the prompt, and have the model answer from it. → [What is RAG](/practical-rag-guide/guide/01-foundations/what-is-rag/)

### Recall@k

The share of the needed facts that are among the first *k* results. For most RAG systems, it's the most important number for the search. With vector indexes, *recall* also means how many of the true nearest neighbours were found. → [Evaluating retrieval](/practical-rag-guide/guide/04-operations/evaluating-retrieval/#three-metrics)

### Reciprocal rank fusion (RRF)

A way to merge several result lists. It uses only the position in each list, so scores on different scales don't matter. → [Hybrid search](/practical-rag-guide/guide/03-advanced/hybrid-search/#merging-two-ranked-lists)

### Recursive chunking

Splitting a text at the largest boundary that fits: first headings, then paragraphs, then sentences. → [Chunking strategies](/practical-rag-guide/guide/02-pipeline/chunking/#three-strategies)

### Reranking

Sorting the first results again with a slower, more accurate model, and keeping only the best. → [Reranking](/practical-rag-guide/guide/03-advanced/reranking/)

### Retrieval

Finding the passages that fit a question. The R in RAG. → [Retrieval basics](/practical-rag-guide/guide/02-pipeline/retrieval-basics/)

### Router

The step that decides which source or index to search. → [Query routing](/practical-rag-guide/guide/03-advanced/query-routing/#three-ways-to-route)

## S

### Self-querying

A model reads conditions such as "under 400 euros" from the question and fills in the matching filters. → [Metadata filtering](/practical-rag-guide/guide/03-advanced/metadata-filtering/#self-querying-filters-from-the-question)

### Semantic cache

A cache that also returns a stored answer for a *similar* question. Risky, because similar questions can have different answers. → [Cost and latency](/practical-rag-guide/guide/04-operations/cost-and-latency/#semantic-caching-tempting-and-risky)

### Semantic chunking

Splitting a text where the topic changes, measured by comparing the embeddings of neighbouring sentences. → [Chunking strategies](/practical-rag-guide/guide/02-pipeline/chunking/#three-strategies)

### Sentence window

The search matches a single sentence, and the model gets it together with the sentences around it. → [Small-to-big](/practical-rag-guide/guide/03-advanced/small-to-big/#sentence-window)

### Small-to-big retrieval

Searching with small pieces, which match precisely, and giving the model the larger text around them. → [Small-to-big](/practical-rag-guide/guide/03-advanced/small-to-big/)

### Span

One step within a trace, with a start, an end and details such as the model or the number of tokens. → [Observability](/practical-rag-guide/guide/04-operations/observability/#why-normal-logs-arent-enough)

### Standalone question

A follow-up question rewritten so that it makes sense without the conversation. → [Conversational RAG](/practical-rag-guide/guide/02-pipeline/conversational-rag/#rewriting-the-question)

### Streaming

Showing an answer while it's still being written, so that the user can start reading early. → [Cost and latency](/practical-rag-guide/guide/04-operations/cost-and-latency/#where-the-time-goes)

### Summary index

An index of document summaries. The search first picks the right documents with it, then the chunks inside them. → [Hierarchical indexes](/practical-rag-guide/guide/03-advanced/hierarchical-indexes/#two-step-search-documents-first-then-chunks)

### System prompt

The fixed part of a prompt with the rules for every answer. Also called *instructions*. → [Prompting with context](/practical-rag-guide/guide/02-pipeline/prompting-with-context/#the-parts-of-a-rag-prompt)

## T

### Test set

Questions with known evidence and answers. You run it after every change to see whether the system got better or worse. → [Building a test set](/practical-rag-guide/guide/04-operations/building-a-test-set/)

### Threshold

A limit for the distance or score of a result. What doesn't reach it is dropped, so the search can also return nothing. → [Retrieval basics](/practical-rag-guide/guide/02-pipeline/retrieval-basics/#similarity-thresholds-when-to-return-nothing)

### Time to first token

How long it takes until the first word of an answer appears. → [Cost and latency](/practical-rag-guide/guide/04-operations/cost-and-latency/#where-the-time-goes)

### Token

The unit in which models read and write text: a short word or a part of one. Limits and prices are counted in tokens. → [How LLMs use context](/practical-rag-guide/guide/01-foundations/how-llms-use-context/#tokens)

### Tokenizer

The program that splits text into tokens. For keyword search, it decides what counts as a word, for example whether `RDG-3` stays in one piece. → [Hybrid search](/practical-rag-guide/guide/03-advanced/hybrid-search/#the-tokenizer-matters-more-than-the-parameters)

### Top-k

The *k* best results of a search. With *k* = 5, the model gets five chunks. → [Retrieval basics](/practical-rag-guide/guide/02-pipeline/retrieval-basics/#top-k-how-many-chunks)

### Trace

The record of one question on its way through the system: what was searched, found and answered, and how long each step took. → [Observability](/practical-rag-guide/guide/04-operations/observability/)

## U

### Upsert

A database command that updates a record if its ID exists and adds it if not. → [Indexing](/practical-rag-guide/guide/02-pipeline/indexing/#keeping-the-index-in-sync)

## V

### Vector

A list of numbers. In this guide, it's nearly always the embedding of a text. → [Embeddings](/practical-rag-guide/guide/01-foundations/embeddings/#from-words-to-points-in-space)

### Vector store

A database that stores vectors along with their texts and metadata and quickly finds the closest ones. Also called a vector database. → [Vector databases](/practical-rag-guide/guide/01-foundations/vector-databases/)
