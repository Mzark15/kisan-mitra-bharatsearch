import json
import time
import numpy as np

from backend.config import ROOT_DIR, EMBEDDING_DIM, PARAM_MODEL
from backend.services.param_embedding import get_embedding

CORPUS_PATH = ROOT_DIR / "data/documents/corpus.json"
INDEX_DIR = ROOT_DIR / "indexes"

INDEX_DIR.mkdir(parents=True, exist_ok=True)

with open(CORPUS_PATH, encoding="utf-8") as f:
    documents = json.load(f)

if not documents:
    raise ValueError("Corpus is empty")

vectors = []

start = time.perf_counter()

print(f"Indexing {len(documents)} documents...\n")

for i, document in enumerate(documents, start=1):

    text = (
        f"Crop: {document['crop']}. "
        f"Condition: {document['name']}. "
        f"Category: {document['category']}. "
        f"Symptoms: {document['text']}"
    )

    vector = get_embedding(text)

    norm = np.linalg.norm(vector)

    if norm == 0:
        raise ValueError("Zero-length embedding")

    vector = vector / norm

    vectors.append(vector)

    print(
        f"[{i}/{len(documents)}] "
        f"{document['name']} indexed"
    )

matrix = np.stack(vectors).astype(np.float32)

np.save(INDEX_DIR / "embeddings.npy", matrix)

with open(
    INDEX_DIR / "metadata.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        {
            "model": PARAM_MODEL,
            "dimensions": EMBEDDING_DIM,
            "documents": documents
        },
        f,
        ensure_ascii=False,
        indent=2
    )

elapsed = time.perf_counter() - start

print("\nIndex creation successful!")
print("Total documents:", len(documents))
print("Embedding matrix:", matrix.shape)
print("Index size:", matrix.nbytes, "bytes")
print("Total time:", round(elapsed, 3), "seconds")
