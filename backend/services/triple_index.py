import json
import numpy as np

from backend.config import (
    ROOT_DIR,
    PARAM_MODEL,
    EMBEDDING_DIM
)

ENGLISH_WEIGHT = 0.10
MULTILINGUAL_WEIGHT = 0.30
SYMPTOM_WEIGHT = 0.60

RELEVANCE_THRESHOLD = 0.60
RRF_K = 60


class IndexStore:

    def __init__(self, folder):

        path = ROOT_DIR / folder

        self.embeddings = np.load(
            path / "embeddings.npy",
            allow_pickle=False
        ).astype(np.float64)

        metadata = json.loads(
            (path / "metadata.json")
            .read_text(encoding="utf-8")
        )

        self.documents = metadata["documents"]

        if metadata["model"] != PARAM_MODEL:
            raise ValueError("Model mismatch")

        if self.embeddings.shape != (
            len(self.documents),
            EMBEDDING_DIM
        ):
            raise ValueError("Invalid index shape")

        if not np.all(np.isfinite(self.embeddings)):
            raise ValueError("Invalid index values")

        print(
            f"{folder}: "
            f"{len(self.documents)} vectors loaded"
        )

    def search(self, vector):

        scores = np.clip(
            np.sum(self.embeddings * vector, axis=1),
            -1.0,
            1.0
        )

        if not np.all(np.isfinite(scores)):
            raise ValueError("Invalid similarity scores")

        results = {}

        for index in np.argsort(scores)[::-1]:

            doc = self.documents[index]
            condition = doc["id"]

            if condition in results:
                continue

            results[condition] = {
                "rank": len(results) + 1,
                "similarity": float(scores[index]),
                "language": doc.get("language", "en")
            }

        return results


class TripleIndexStore:

    def __init__(self):

        self.english = IndexStore("indexes")

        self.multilingual = IndexStore(
            "indexes_multilingual"
        )

        self.symptoms = IndexStore(
            "indexes_symptoms"
        )

        self.documents = self.english.documents

        self.canonical = {
            doc["id"]: doc
            for doc in self.documents
        }

    def search(self, query_vector, top_k=3):

        vector = np.asarray(
            query_vector,
            dtype=np.float64
        )

        if vector.shape != (EMBEDDING_DIM,):
            raise ValueError("Invalid query shape")

        norm = np.linalg.norm(vector)

        if not np.isfinite(norm) or norm == 0:
            raise ValueError("Invalid query vector")

        vector = vector / norm

        indexes = [
            (
                "english",
                self.english.search(vector),
                ENGLISH_WEIGHT
            ),
            (
                "multilingual",
                self.multilingual.search(vector),
                MULTILINGUAL_WEIGHT
            ),
            (
                "symptom",
                self.symptoms.search(vector),
                SYMPTOM_WEIGHT
            )
        ]

        fused = {}

        for name, results, weight in indexes:

            for condition, item in results.items():

                entry = fused.setdefault(
                    condition,
                    {
                        "fusion_score": 0.0,
                        "similarity": -1.0
                    }
                )

                entry["fusion_score"] += (
                    weight / (RRF_K + item["rank"])
                )

                entry[f"{name}_rank"] = item["rank"]

                entry[f"{name}_similarity"] = (
                    item["similarity"]
                )

                if item["similarity"] > entry["similarity"]:

                    entry["similarity"] = (
                        item["similarity"]
                    )

                    entry["matched_language"] = (
                        item["language"]
                    )

        ordered = sorted(
            fused.items(),
            key=lambda item: item[1]["fusion_score"],
            reverse=True
        )

        output = []

        for condition, scores in ordered:

            result = {
                **self.canonical[condition],
                **scores,
                "rank": len(output) + 1
            }

            output.append(result)

            if len(output) >= top_k:
                break

        return output
