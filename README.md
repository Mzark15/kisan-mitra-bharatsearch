# Kisan Mitra — BharatSearch

### Multilingual Agricultural Semantic Search Powered by BharatGen Param 2

Developed by Mayur Sudhakar Zarkar

BharatGen Embeddathon | Techfest IIT Bombay

## Problem Statement

Indian farmers face language and accessibility barriers
when searching for agricultural information. Conventional
keyword-based search may fail to retrieve relevant information
when symptoms are described in regional languages.

Kisan Mitra — BharatSearch addresses this challenge through
multilingual semantic retrieval and visual symptom selection.

## Solution

BharatSearch is an agricultural knowledge discovery platform
that enables users to describe rice crop symptoms in their
preferred language or select reference photographs resembling
the symptoms observed in their fields.

The system retrieves relevant agricultural information using
BharatGen Param 2 Embedding without relying on generative LLMs.

## Key Features

- English, Hindi, Marathi and Tamil support
- Multilingual semantic symptom search
- Visual symptom selection
- 11 rice conditions, including a healthy reference
- 143 indexed embedding vectors
- Weighted triple-index retrieval
- Deterministic domain validation
- Source-referenced agricultural information
- Multilingual agricultural guidance
- Responsive farmer-facing interface
- Technical evaluation dashboard
- Expandable technical search details

## System Architecture

```mermaid
flowchart TD
    A[Multilingual Text or Visual Selection] --> B[Domain Guard]
    B -->|Unsupported| C[Localized Rejection]
    B -->|Allowed| D[Param 2 Embedding]
    D --> E[English Index]
    D --> F[Multilingual Index]
    D --> G[Symptom Index]
    E --> H[Weighted Reciprocal Rank Fusion]
    F --> H
    G --> H
    H --> I[Relevance Filtering]
    I --> J[Top 3 Matching Conditions]
    J --> K[Knowledge Base]
    K --> L[Localized Search Results]
```
## Retrieval Architecture
The system uses three complementary indexes.
Index	Vectors	Fusion Weight
English	11	0.10
Multilingual	44	0.30
Symptom	88	0.60
Total	143	1.00
Embedding model: param2-embedding

Embedding dimensions: 2048

Similarity: Cosine similarity

Fusion method: Weighted Reciprocal Rank Fusion

RRF constant: 60

Relevance threshold: 0.60

Vector storage: NumPy

The 143 vectors represent multiple descriptions of 11
unique rice conditions, not 143 independent conditions.
## Innovation
Rather than relying on a single document representation,
BharatSearch combines English descriptions, multilingual
descriptions and symptom-focused representations.

Weighted rank fusion combines retrieval evidence from all
three indexes.

A deterministic domain guard prevents supported categories
of out-of-scope queries from consuming embedding API calls.
## Evaluation
### Development Benchmark
108 synthetic multilingual queries:
- 88 relevant symptom queries
- 20 unrelated queries
Metric	V1	Optimized V2
Hit@1	62.50%	72.73%
Recall@3	89.77%	94.32%
MRR@3	0.7405	0.8258
This benchmark was used for retrieval configuration
selection and threshold calibration.
### Fresh Benchmark
64 additional synthetic queries:
- 44 relevant symptom queries
- 20 out-of-scope queries
Metric	V1	V2
Hit@1	70.45%	72.73%
Recall@3	90.91%	93.18%
MRR@3	0.7992	0.8182
Out-of-scope rejection	30%	30%
### Domain Guard Analysis
Post-hoc evaluation on the same fresh benchmark:
Metric	Before Guard	After Guard
Out-of-scope rejection	30%	90%
Hit@1	72.73%	72.73%
Recall@3	93.18%	93.18%
False rejection	0%	0%
The domain guard was developed after examining benchmark
failures. These results are not independent validation.
## Technology Stack
- Python
- FastAPI
- Uvicorn
- BharatGen Param 2 Embedding
- NumPy
- HTTPX
- HTML
- CSS
- JavaScript
- JSON knowledge base
## Model Compliance
BharatGen Param 2 Embedding is the only AI model invoked
by the application.

The application does not use:
- Generative large language models
- Additional embedding models
- Neural reranking models
- Image classification models
- Runtime machine translation models
Visual symptom selection uses static reference images
mapped to predefined textual symptom descriptions.
## Local Installation
Create and activate a virtual environment:

python3 -m venv .venv
source .venv/bin/activate

Install dependencies:

pip install -r requirements.txt

Configure environment variables:

cp .env.example .env

Provide your authorized BharatGen API key in .env.

Start the application:

python -m uvicorn backend.main:app --port 8000
## Application URLs
- Farmer interface: http://localhost:8000/app/
- Evaluation dashboard: http://localhost:8000/app/evaluation.html
- API documentation: http://localhost:8000/docs
- Health endpoint: http://localhost:8000/api/v1/health
- Evaluation endpoint: http://localhost:8000/api/v1/evaluation
## Agricultural Knowledge Sources
Reference material includes resources from:
- International Rice Research Institute
- Tamil Nadu Agricultural University
- Indian agricultural research institutions
Reference photographs were obtained from the Kaggle
Paddy Disease Classification dataset.

Source verification, expert review and image redistribution
permissions must be completed before public release.
## Limitations
- Currently limited to rice crops.
- Evaluation queries are synthetic.
- Agricultural expert validation is pending.
- Regional-language translations require expert review.
- Domain guard coverage is limited to predefined rules.
- Semantic similarity is not a disease probability.
- Visual selection is not automatic image diagnosis.
- Search results are not confirmed diagnoses or verified
  treatment recommendations.
## Future Scope
- Additional crops and agricultural conditions
- More Indian languages
- Expert-validated agricultural knowledge
- Field-level usability studies
- Larger independent evaluation datasets
- Expanded multilingual symptom representations
## Author
Mayur Sudhakar Zarkar

GitHub: https://github.com/Mzark15
## Acknowledgements
BharatGen for Param 2 Embedding and the Embeddathon.

BharatSearch builds upon the concept of the earlier
Kisan Mitra agricultural project co-developed by
Mayur and Raj under MRFOUNDERS.

The competition-specific retrieval application is
implemented as a separate codebase.

## Docker Deployment

Build the container image:

    docker build -t kisan-mitra-bharatsearch:v2.1 .

Run the application locally:

    docker run -d --name bharatsearch-v2 \
      --env-file .env \
      -p 127.0.0.1:8001:8000 \
      kisan-mitra-bharatsearch:v2.1

Access the farmer interface on localhost port 8001,
under the /app/ route.

## API Protection

- Per-client rate limit: 10 searches per minute
- Global rate limit: 60 searches per minute
- Maximum concurrent searches: 3
- HTTP 429 for rate-limited requests
- Server-side API credential management
- Deterministic domain validation
- Non-root Docker container

The rate limiter is designed for a single-process
competition demonstration. It is not a hard API
spending cap.
