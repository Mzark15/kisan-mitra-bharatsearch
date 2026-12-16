from backend.services.vector_store import VectorStore
from backend.services.multilingual_store import MultilingualStore


class DualIndexStore:

    def __init__(self):

        self.english = VectorStore()
        self.multilingual = MultilingualStore()

        self.documents = self.english.documents

    def search(
        self,
        query_vector,
        top_k=3,
        english_weight=0.5,
        k=60
    ):

        multilingual_weight = 1 - english_weight

        english_results = self.english.search(
            query_vector,
            top_k=len(self.documents)
        )

        multilingual_results = self.multilingual.search(
            query_vector,
            top_k=len(self.documents)
        )

        fused = {}

        for result in english_results:

            item = result.copy()

            item["english_rank"] = result["rank"]
            item["english_similarity"] = result["similarity"]

            item["fusion_score"] = (
                english_weight / (k + result["rank"])
            )

            fused[result["id"]] = item

        for result in multilingual_results:

            item = fused[result["id"]]

            item["multilingual_rank"] = result["rank"]

            item["multilingual_similarity"] = (
                result["similarity"]
            )

            item["matched_language"] = (
                result["matched_language"]
            )

            item["fusion_score"] += (
                multilingual_weight /
                (k + result["rank"])
            )

            item["similarity"] = max(
                item["english_similarity"],
                item["multilingual_similarity"]
            )

        ranked = sorted(
            fused.values(),
            key=lambda item: item["fusion_score"],
            reverse=True
        )[:top_k]

        for rank, item in enumerate(ranked, 1):

            item["rank"] = rank

            item["fusion_score"] = round(
                item["fusion_score"], 8
            )

        return ranked
