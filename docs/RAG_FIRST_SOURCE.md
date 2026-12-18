# RAG first-source seed

## What was added
The first seed source is a concise, attributed research digest derived from:

Alam, Z., Ali, Y., & Pamucar, D. (2024). Elevating Pakistan’s flood preparedness: A fuzzy multi-criteria decision making approach. *Financial Innovation, 10*, Article 140. https://doi.org/10.1186/s40854-024-00659-7

The publisher identifies the article as open access under CC BY 4.0. The digest records the attribution, DOI, publisher URL, printed page references, and licence. It is a paraphrased AI-generated digest, not a copy of the publisher's full article. Human subject-matter review is recommended before substantive policy use.

## Build the local vector index

From the repository root, install the optional RAG dependencies and run:

```bash
pip install -r requirements.txt
pip install -r requirements-rag.txt
python scripts/build_rag_index.py
```

The script reads `knowledge_base/registry.json`, ingests only records that pass the registry eligibility gate, creates chunks and embeddings, and writes `knowledge_base/vector_index.npz`. It does not download source documents or bypass registry checks.

## Streamlit deployment
The advisor page reads `RAG_INDEX_PATH` if configured; otherwise it expects `knowledge_base/vector_index.npz`. The runtime also needs the optional `requirements-rag.txt` dependencies to create query embeddings. Add those dependencies to the deployment environment before enabling evidence-grounded mode. Do not enable evidence-grounded mode until the index file is deployed and the embedding model is available.

## Validation query
After building and deploying the index, ask:

> According to the indexed Pakistan flood-preparedness study, which factors intensify flood impacts and which mitigation strategies ranked highest? Cite the source and distinguish study findings from current local conditions.

Expected behavior: the answer attributes findings to Alam et al. (2024), identifies the article's methodology and page references, and explicitly avoids presenting national study results as current district-level measurements or operational advice.

## Important boundary
The existing NDMA post-monsoon report remains ineligible because its reuse permission has not been established. Do not change its registry status to make indexing succeed.
