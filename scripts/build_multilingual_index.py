import json
import time
import numpy as np

from backend.config import (
    ROOT_DIR,
    PARAM_MODEL,
    EMBEDDING_DIM
)

from backend.services.param_embedding import get_embedding

CORPUS = (
    ROOT_DIR / "data/documents/corpus_multilingual.json"
)

INDEX_DIR = ROOT_DIR / "indexes_multilingual"
INDEX_DIR.mkdir(exist_ok=True)

with open(CORPUS, encoding="utf-8") as f:
    documents = json.load(f)

vectors = []
start = time.perf_counter()

for i, document in enumerate(documents, 1):

    text = (
        f"{document['name']}. "
        f"{document['text']}"
    )

    vector = get_embedding(text)

    norm = np.linalg.norm(vector)

    if norm == 0:
        raise ValueError("Zero-length embedding")

    vectors.append(vector / norm)

    print(
        f"[{i}/{len(documents)}] "
        f"{document['document_id']} indexed"
    )

matrix = np.stack(vectors).astype(np.float32)

np.save(
    INDEX_DIR / "embeddings.npy",
    matrix
)

with open(
    INDEX_DIR / "metadata.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump({
        "model": PARAM_MODEL,
        "dimensions": EMBEDDING_DIM,
        "documents": documents
    }, f, ensure_ascii=False, indent=2)

print("\nMultilingual index created successfully!")
print("Embedding matrix:", matrix.shape)
print("Index size:", matrix.nbytes, "bytes")
print("Time:", round(time.perf_counter() - start, 2))
