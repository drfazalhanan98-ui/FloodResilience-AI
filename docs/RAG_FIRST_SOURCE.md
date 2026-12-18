# RAG first-source seed

## What was added
The first seed source is an attributed research digest derived from:

Alam, Z., Ali, Y., & Pamucar, D. (2024). Elevating Pakistan’s flood preparedness: A fuzzy multi-criteria decision making approach. *Financial Innovation, 10*, Article 140. https://doi.org/10.1186/s40854-024-00659-7

The publisher identifies the article as open access under CC BY 4.0. The digest records attribution, DOI, publisher URL, printed page references, and licence. It is an AI-generated paraphrased digest, not the publisher's full article. Human subject-matter review is recommended before substantive policy use.

## Runtime behavior
The advisor defaults to a dependency-light, deterministic word-and-bigram feature-hashing backend. This is **lexical retrieval**, not semantic search. It avoids downloading a large embedding model in the Streamlit runtime and is suitable as a hackathon prototype baseline.

When no index file exists, evidence-grounded mode builds one on first use from local files whose registry records pass all existing eligibility checks. The app does not download documents, infer reuse permission, or index the NDMA report while its permission status remains unknown. The index is saved to the configured path; ephemeral hosting may rebuild it after a restart.

## Optional semantic backend
For a later deployment with sufficient memory and installation time, set `RAG_EMBEDDING_BACKEND=sentence-transformers`, install `requirements-rag.txt`, and build the index with the same backend and model identity. The index must be rebuilt whenever the backend/model/revision changes.

## Manual index build
From the repository root:

```bash
pip install -r requirements.txt
python scripts/build_rag_index.py
```

For optional semantic embeddings:

```bash
pip install -r requirements-rag.txt
RAG_EMBEDDING_BACKEND=sentence-transformers python scripts/build_rag_index.py
```

The script writes `knowledge_base/vector_index.npz`. It ingests only records that pass the registry eligibility gate and does not download source documents.

## Validation query
Ask:

> According to the indexed Pakistan flood-preparedness study, which factors intensify flood impacts and which mitigation strategies ranked highest? Cite the source and distinguish study findings from current local conditions.

Expected behavior: attribute findings to Alam et al. (2024), identify methodology and page references, and avoid presenting national study results as current district-level measurements or operational advice.

## Important boundary
The NDMA post-monsoon report remains ineligible because its reuse permission has not been established. Do not change its registry status to make indexing succeed.
