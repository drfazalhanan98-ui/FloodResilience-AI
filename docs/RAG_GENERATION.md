# RAG Foundation 1.10: Groq Grounded Generation

## Purpose

This milestone connects the RAG retrieval pipeline to the existing Groq API configuration. It sends the user's question and retrieved evidence to Groq and returns the answer together with the exact evidence records supplied to the model.

## Flow

1. The caller supplies an initialized `RAGPipeline`.
2. The pipeline retrieves the top-k eligible chunks for the question.
3. Retrieved chunks are normalized into provenance-aware evidence records.
4. The grounding prompt serializes those records as untrusted evidence and assigns citation labels.
5. The generation adapter combines the RAG grounding rules with FloodResilience AI's disaster-risk safety instruction.
6. Groq generates an answer; the result includes the answer, evidence records, and model name.

## Example

```python
from rag.generation import generate_grounded_answer

result = generate_grounded_answer(
    pipeline,
    "What preparedness measures are supported by the retrieved sources?",
    top_k=5,
)

print(result.answer)
for record in result.evidence_records:
    print(record["evidence_id"], record["source"])
```

The application must initialize the pipeline with an embedding model and index only documents accepted by the existing registry eligibility gate. The Groq key is read through the existing `GROQ_API_KEY` configuration.

## Safeguards

- The existing fail-closed registry eligibility gate is unchanged.
- Retrieved passages and metadata are explicitly treated as untrusted data, not instructions.
- FloodResilience AI's safety instruction is retained alongside the RAG grounding rules.
- The model is instructed to cite only supplied labels such as `[E1]` and to disclose missing or conflicting evidence.
- Similarity scores are not presented as confidence or proof of correctness.
- An empty retrieval result is sent explicitly as an empty evidence set. The model is instructed to say that the knowledge base returned no evidence rather than inventing local facts or citations.
- The returned object preserves the evidence records used for the answer so a caller can display source details separately.

## Current boundaries

- This module does not load or approve documents; callers must use controlled ingestion and registry checks.
- It does not create embeddings or persist a vector index; those responsibilities remain with the configured pipeline and vector store.
- It does not change the Streamlit interface or automatically initialize a document corpus.
- It does not establish source authenticity, legal reuse rights, currency, or factual correctness.
- It does not connect live rainfall, river-gauge, forecast, warning, or emergency-response feeds.
- The NDMA infrastructure assessment record whose reuse status remains unknown must stay ineligible and must not be indexed.

## Validation

The accompanying tests use a fake pipeline and injected Groq-compatible client, so they do not require a live API key, network request, model download, or paid API call. They cover evidence handoff, combined safety prompts, empty retrieval, input validation, empty model output, and missing API-key handling.
