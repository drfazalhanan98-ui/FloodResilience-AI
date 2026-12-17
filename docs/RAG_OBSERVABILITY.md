# RAG Foundation 1.17 — Retrieval Observability

## Purpose
Capture a small, structured diagnostic record for each retrieval attempt. The trace helps diagnose retrieval latency, empty results, and failures without retaining user questions or retrieved passages.

## Usage
Tracing is optional. Supply a callback when constructing the pipeline, then inspect the latest trace or forward records to an approved telemetry sink:

```python
from rag.pipeline import RAGPipeline

def record_trace(trace):
    # Send trace.to_dict() to an approved, access-controlled sink.
    print(trace.to_dict())

pipeline = RAGPipeline(embedder, trace_callback=record_trace)
evidence = pipeline.retrieve_evidence("What supports community flood readiness?")
print(pipeline.last_trace)
```

The callback receives a frozen `RetrievalTrace`. `to_dict()` returns JSON-friendly metadata. If the callback raises an exception, retrieval continues; telemetry must not become a dependency for answering.

## Recorded fields
- Opaque trace ID and UTC start timestamp.
- Retrieval duration in milliseconds and requested `top_k`.
- Indexed chunk count and number of retrieved evidence records.
- Retrieved document IDs and evidence/chunk IDs.
- Success/error status and, on failure, the exception class name only.

## Privacy and security
Traces intentionally exclude raw queries, retrieved passage text, source URLs, source metadata, credentials, and exception messages. Treat document/evidence identifiers as potentially sensitive operational metadata: apply access controls, retention limits, and institutional logging policies before exporting traces. Do not add user content to callbacks or external logging sinks.

The trace is in-memory on the pipeline as `last_trace`; no persistent logging or external telemetry service is configured by this milestone.

## Limitations
This is retrieval-operation observability only. It does not trace indexing, embedding provider internals, Groq generation, Streamlit sessions, or user activity. Duration is local elapsed time and is not a service-level guarantee. The trace does not establish retrieval quality, source authenticity, rights, or operational readiness.
