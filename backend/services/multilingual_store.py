import json
import numpy as np

from backend.config import (
    ROOT_DIR,
    EMBEDDING_DIM,
    PARAM_MODEL
)


class MultilingualStore:

    def __init__(self):

        path = ROOT_DIR / "indexes_multilingual"

        self.embeddings = np.load(
            path / "embeddings.npy",
            allow_pickle=False
        )

        with open(
            path / "metadata.json",
            encoding="utf-8"
        ) as f:
            metadata = json.load(f)

        self.documents = metadata["documents"]

        if metadata["model"] != PARAM_MODEL:
            raise ValueError("Embedding model mismatch")

        if self.embeddings.shape != (
            len(self.documents), EMBEDDING_DIM
        ):
            raise ValueError("Invalid index dimensions")

        if not np.all(np.isfinite(self.embeddings)):
            raise ValueError("Invalid index values")

        print(
            "Multilingual index loaded:",
            len(self.documents)
        )

    def search(self, query_vector, top_k=3):

        query_vector = np.asarray(
            query_vector,
            dtype=np.float32
        )

        if query_vector.shape != (EMBEDDING_DIM,):
            raise ValueError("Invalid query dimensions")

        norm = np.linalg.norm(query_vector)

        if not np.isfinite(norm) or norm == 0:
            raise ValueError("Invalid query vector")

        query_vector = query_vector / norm

        scores = np.sum(
            self.embeddings.astype(np.float64)
            * query_vector.astype(np.float64),
            axis=1
        )

        if not np.all(np.isfinite(scores)):
            raise ValueError("Invalid similarity scores")

        scores = np.clip(scores, -1.0, 1.0)

        indices = np.argsort(scores)[::-1]

        results = []
        seen = set()

        for index in indices:

            document = self.documents[index].copy()

            disease_id = document["id"]

            if disease_id in seen:
                continue

            seen.add(disease_id)

            document["rank"] = len(results) + 1

            document["similarity"] = round(
                float(scores[index]), 4
            )

            document["matched_language"] = (
                document["language"]
            )

            results.append(document)

            if len(results) >= top_k:
                break

        return results
