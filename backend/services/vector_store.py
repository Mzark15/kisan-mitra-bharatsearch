import json
import numpy as np

from backend.config import (
    ROOT_DIR,
    EMBEDDING_DIM,
    PARAM_MODEL
)


class VectorStore:

    def __init__(self):

        index_dir = ROOT_DIR / "indexes"

        self.embeddings = np.load(
            index_dir / "embeddings.npy",
            allow_pickle=False
        )

        with open(
            index_dir / "metadata.json",
            encoding="utf-8"
        ) as f:
            metadata = json.load(f)

        self.documents = metadata["documents"]

        if metadata["model"] != PARAM_MODEL:
            raise ValueError("Embedding model mismatch")

        expected_shape = (
            len(self.documents),
            EMBEDDING_DIM
        )

        if self.embeddings.shape != expected_shape:
            raise ValueError("Invalid index dimensions")

        if not np.all(np.isfinite(self.embeddings)):
            raise ValueError("Invalid index values")

        print(
            f"Vector store loaded: "
            f"{len(self.documents)} documents"
        )

    def search(self, query_vector, top_k=3):

        query_vector = np.asarray(
            query_vector,
            dtype=np.float32
        )

        if query_vector.shape != (EMBEDDING_DIM,):
            raise ValueError("Invalid query dimensions")

        if not np.all(np.isfinite(query_vector)):
            raise ValueError("Invalid query values")

        norm = np.linalg.norm(query_vector)

        if norm == 0:
            raise ValueError("Invalid query vector")

        query_vector = query_vector / norm

        scores = self.embeddings @ query_vector

        top_k = min(
            max(1, top_k),
            len(self.documents)
        )

        indices = np.argsort(scores)[::-1][:top_k]

        results = []

        for rank, index in enumerate(indices, start=1):

            document = self.documents[index].copy()

            document["rank"] = rank
            document["similarity"] = round(
                float(scores[index]), 4
            )

            results.append(document)

        return results
