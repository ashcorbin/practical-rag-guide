"""Tracing for the Practical RAG Guide (Part 4).

Records one trace per question with OpenTelemetry: what was searched, what came back with
which score, what the model was sent and what it cost in time and tokens. Spans are written
to traces.jsonl, and also to any tracing tool if OTEL_EXPORTER_OTLP_ENDPOINT is set.

    pip install -r examples/requirements.txt
    python examples/04-operations/trace_rag.py run --content            # no API key needed
    python examples/04-operations/trace_rag.py report
    python examples/04-operations/trace_rag.py show <first characters of a trace ID>
    export OPENAI_API_KEY=...
    python examples/04-operations/trace_rag.py run --content --live
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

from evaluate_answers import ANSWER_PROMPT, MODEL, NOT_FOUND, format_sources, unknown_numbers
from evaluate_retrieval import HERE, read_jsonl
from hybrid_search import BM25  # evaluate_retrieval adds the folder to the path
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (BatchSpanProcessor, SimpleSpanProcessor, SpanExporter,
                                            SpanExportResult)

PROMPT_VERSION = "2026-12-17"  # change it together with the prompt
INDEX_VERSION = "shop-docs-v1"
WEAK_SCORE = 1.0               # chosen by looking at traces; depends on your search and data
tracer = trace.get_tracer("practical-rag-guide")


class JsonlExporter(SpanExporter):
    """Writes each finished span as one line. Good for trying things out, not for production."""

    def __init__(self, path: Path):
        self.file = path.open("a", encoding="utf-8")

    def export(self, spans) -> SpanExportResult:
        for span in spans:
            self.file.write(json.dumps({
                "trace": trace.format_trace_id(span.context.trace_id),
                "span": trace.format_span_id(span.context.span_id),
                "parent": trace.format_span_id(span.parent.span_id) if span.parent else None,
                "name": span.name, "start": span.start_time, "end": span.end_time,
                "error": span.status.description if not span.status.is_ok else None,
                "attributes": dict(span.attributes or {}),
            }) + "\n")
        self.file.flush()
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        self.file.close()


def set_up_tracing(path: Path) -> TracerProvider:
    provider = TracerProvider(resource=Resource.create({"service.name": "shop-assistant"}))
    provider.add_span_processor(SimpleSpanProcessor(JsonlExporter(path)))
    if os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)
    return provider


class Assistant:
    """A small RAG pipeline in which every step opens its own span."""

    def __init__(self, chunks: dict[str, dict], k: int, live: bool, content: bool):
        self.chunks, self.k, self.live, self.content = chunks, k, live, content
        self.bm25 = BM25({i: f"{c['title']}\n{c['text']}" for i, c in chunks.items()})

    def answer(self, question: str) -> tuple[str, str]:
        """Returns the answer and the trace ID. Store the ID with the answer you show."""
        with tracer.start_as_current_span("rag.answer") as span:
            span.set_attributes({"rag.prompt_version": PROMPT_VERSION, "rag.index_version": INDEX_VERSION})
            if self.content:  # questions can contain personal data, so this is a choice
                span.set_attribute("rag.question", question)
            ids = self.retrieve(question)
            sources = format_sources(ids, self.chunks)
            answer = self.generate(question, ids, sources)
            span.set_attributes({
                "rag.refused": NOT_FOUND in answer,
                "rag.unknown_numbers": sorted(unknown_numbers(sources, answer)),
            })
            if self.content:
                span.set_attribute("rag.answer", answer)
            return answer, trace.format_trace_id(span.get_span_context().trace_id)

    def retrieve(self, question: str) -> list[str]:
        with tracer.start_as_current_span("retrieval shop-docs") as span:
            ids = self.bm25.search(question)[:self.k]
            scores = [round(self.bm25.score(question, i), 2) for i in ids]
            span.set_attributes({
                "gen_ai.operation.name": "retrieval",
                "gen_ai.data_source.id": "shop-docs",
                "rag.k": self.k,
                "rag.top_score": scores[0] if scores else 0.0,
                # Attributes can't hold a list of objects, so it's stored as JSON text.
                "gen_ai.retrieval.documents": json.dumps(
                    [{"id": i, "score": s} for i, s in zip(ids, scores)]),
            })
            return ids

    def generate(self, question: str, ids: list[str], sources: str) -> str:
        model = MODEL if self.live else "stand-in"
        with tracer.start_as_current_span(f"chat {model}", kind=trace.SpanKind.CLIENT) as span:
            span.set_attributes({"gen_ai.operation.name": "chat", "gen_ai.request.model": model,
                                 "rag.source_chars": len(sources)})
            if not self.live:  # stands in for a model: repeats the best chunk, or gives up
                weak = not ids or self.bm25.score(question, ids[0]) < WEAK_SCORE
                return NOT_FOUND if weak else self.chunks[ids[0]]["text"]

            from openai import OpenAI

            response = OpenAI().responses.create(  # an exception here is recorded on the span
                model=model, instructions=ANSWER_PROMPT,
                input=f"<sources>\n{sources}\n</sources>\n\nQuestion: {question}")
            span.set_attributes({
                "gen_ai.provider.name": "openai",
                "gen_ai.response.id": response.id,
                "gen_ai.response.model": response.model,
                "gen_ai.usage.input_tokens": response.usage.input_tokens,
                "gen_ai.usage.output_tokens": response.usage.output_tokens,
                "gen_ai.usage.cache_read.input_tokens": response.usage.input_tokens_details.cached_tokens,
            })
            return response.output_text


def load(path: Path) -> dict[str, list[dict]]:
    if not path.exists():
        sys.exit(f"{path} doesn't exist yet. Start with the run command.")
    traces = defaultdict(list)
    for span in read_jsonl(path):
        traces[span["trace"]].append(span)
    return traces


def milliseconds(span: dict) -> float:
    return (span["end"] - span["start"]) / 1e6


def show(traces: dict[str, list[dict]], prefix: str) -> None:
    matches = [t for t in traces if t.startswith(prefix)]
    if len(matches) != 1:
        sys.exit(f"{len(matches)} traces start with {prefix!r}, need exactly one")
    spans = sorted(traces[matches[0]], key=lambda s: s["start"])

    def print_tree(parent: str | None, depth: int) -> None:
        for span in (s for s in spans if s["parent"] == parent):
            print(f"{'  ' * depth}{span['name']}  {milliseconds(span):.1f} ms"
                  f"{'  ERROR ' + span['error'] if span['error'] else ''}")
            for key, value in span["attributes"].items():
                print(f"{'  ' * depth}    {key} = {value}")
            print_tree(span["span"], depth + 1)

    print(f"trace {matches[0]}")
    print_tree(None, 0)


def report(traces: dict[str, list[dict]]) -> None:
    def percentile(values: list[float], p: float) -> float:
        return sorted(values)[min(int(len(values) * p), len(values) - 1)]

    durations, tokens, flagged = defaultdict(list), 0, []
    for trace_id, spans in traces.items():
        values = {k: v for s in spans for k, v in s["attributes"].items()}
        for span in spans:
            durations[span["name"]].append(milliseconds(span))
        tokens += values.get("gen_ai.usage.input_tokens", 0) + values.get("gen_ai.usage.output_tokens", 0)
        reasons = [reason for reason, hit in (
            ("error", any(s["error"] for s in spans)),
            ("refused", values.get("rag.refused")),
            (f"weak search ({values.get('rag.top_score')})", values.get("rag.top_score", 0) < WEAK_SCORE),
            ("number not in sources", values.get("rag.unknown_numbers"))) if hit]
        if reasons:
            flagged.append((trace_id[:8], ", ".join(reasons), values.get("rag.question", "(not recorded)")))

    print(f"{len(traces)} traces, {tokens} tokens\n\n{'step':<24}{'median ms':>10}{'p95 ms':>10}")
    for name, values in durations.items():
        print(f"{name:<24}{percentile(values, 0.5):>10.1f}{percentile(values, 0.95):>10.1f}")
    print(f"\n{len(flagged)} worth a look")
    for trace_id, reasons, question in flagged:
        print(f"  {trace_id}  {reasons:<29}  {question}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Trace a small RAG pipeline and read the traces.")
    parser.add_argument("--traces", type=Path, default=Path("traces.jsonl"))
    commands = parser.add_subparsers(dest="command", required=True)
    sub = commands.add_parser("run", help="answer the questions of the test set and record traces")
    sub.add_argument("--live", action="store_true", help="call a model (needs an API key)")
    sub.add_argument("--content", action="store_true", help="record questions and answers as well")
    sub.add_argument("--limit", type=int, help="only the first N questions")
    sub.add_argument("--k", type=int, default=3)
    commands.add_parser("report", help="timings, tokens and traces worth a look")
    commands.add_parser("show", help="print one trace as a tree").add_argument("trace_id")
    args = parser.parse_args()

    if args.command == "run":
        provider = set_up_tracing(args.traces)
        chunks = {c["id"]: c for c in read_jsonl(HERE / "data" / "chunks.jsonl")}
        assistant = Assistant(chunks, args.k, args.live, args.content)
        for test in read_jsonl(HERE / "data" / "testset.jsonl")[:args.limit]:
            _, trace_id = assistant.answer(test["question"])
            print(f"{trace_id[:8]}  {test['question']}")
        provider.shutdown()  # sends what is still waiting in the batch processor
    elif args.command == "report":
        report(load(args.traces))
    else:
        show(load(args.traces), args.trace_id)


if __name__ == "__main__":
    main()
