import json
import time
import numpy as np

from backend.config import (
    ROOT_DIR,
    PARAM_MODEL,
    EMBEDDING_DIM
)

from backend.services.param_embedding import get_embedding

source = ROOT_DIR / "data/documents/corpus_symptoms.json"

documents = json.loads(
    source.read_text(encoding="utf-8")
)

output = ROOT_DIR / "indexes_symptoms"
output.mkdir(exist_ok=True)

vectors = []
start = time.perf_counter()

for i, document in enumerate(documents, 1):

    vector = np.asarray(
        get_embedding(document["text"]),
        dtype=np.float32
    )

    norm = np.linalg.norm(vector)

    if (
        vector.shape != (EMBEDDING_DIM,)
        or not np.isfinite(norm)
        or norm == 0
    ):
        raise ValueError("Invalid embedding")

    vectors.append(vector / norm)

    print(
        f"[{i}/{len(documents)}]",
        document["document_id"],
        flush=True
    )

matrix = np.stack(vectors).astype(np.float32)

np.save(output / "embeddings.npy", matrix)

metadata = {
    "model": PARAM_MODEL,
    "dimensions": EMBEDDING_DIM,
    "documents": documents
}

(output / "metadata.json").write_text(
    json.dumps(metadata, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("\nSymptom index created successfully")
print("Shape:", matrix.shape)
print("Index size:", matrix.nbytes, "bytes")
print("Elapsed seconds:", round(
    time.perf_counter() - start, 2
))
