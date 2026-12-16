# Model Usage Disclosure

## Authorized Model

- Provider: BharatGen
- Model: param2-embedding
- Embedding dimensions: 2048

## Model Call Inventory

| Operation | Logical Embedding Calls |
|---|---:|
| English index construction | 11 |
| Multilingual index construction | 44 |
| Symptom index construction | 88 |
| Accepted text search | 1 per query |
| Accepted visual symptom search | 1 per combined query |
| Domain-blocked search | 0 |
| Language switching | 0 |
| Knowledge rendering | 0 |
| Evaluation dashboard | 0 |
| Cached-vector evaluation | 0 |

Index construction requires 143 logical embedding calls.

Development tests and uncached evaluation queries
also invoke the same Param 2 model.

Transport retries may cause additional HTTP requests.

## Central Model Integration

backend/services/param_embedding.py

## Index Construction Scripts

- scripts/build_index.py
- scripts/build_multilingual_index.py
- scripts/build_symptom_index.py

## Runtime Retrieval

- backend/services/retrieval.py
- backend/services/triple_index.py
- backend/services/domain_guard.py

## Non-Model Operations

- Unicode text normalization
- Deterministic domain filtering
- NumPy cosine similarity
- Weighted reciprocal rank fusion
- Condition-level deduplication
- Relevance threshold filtering
- Static language localization
- Static image selection
- JSON knowledge lookup

## Compliance Statement

BharatGen Param 2 Embedding is the only AI model
invoked by the application.

No generative LLM, alternative embedding model,
neural reranker, image classification model or
runtime translation model is invoked.
