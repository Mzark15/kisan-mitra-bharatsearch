import time

from backend.config import PARAM_MODEL

from backend.services.param_embedding import (
    get_embedding
)

from backend.services.domain_guard import (
    validate_domain
)

from backend.services.triple_index import (
    TripleIndexStore,
    ENGLISH_WEIGHT,
    MULTILINGUAL_WEIGHT,
    SYMPTOM_WEIGHT,
    RELEVANCE_THRESHOLD
)


class RetrievalService:

    def __init__(self):

        self.vector_store = TripleIndexStore()

    def search(self, query: str, top_k: int = 3):

        query = query.strip()

        if not query:
            raise ValueError("Query cannot be empty")

        start = time.perf_counter()

        guard = validate_domain(query)

        guard_time = (
            time.perf_counter() - start
        ) * 1000

        response = {
            "query": query,
            "model": PARAM_MODEL,

            "retrieval_method": (
                "weighted_triple_index_rrf"
            ),

            "english_weight": ENGLISH_WEIGHT,

            "multilingual_weight": (
                MULTILINGUAL_WEIGHT
            ),

            "symptom_weight": SYMPTOM_WEIGHT,

            "relevance_threshold": (
                RELEVANCE_THRESHOLD
            ),

            "domain_validation": guard,

            "domain_validation_latency_ms": (
                round(guard_time, 2)
            )
        }

        # Reject unsupported domains before
        # making an embedding API request.

        if not guard["allowed"]:

            response.update({
                "best_similarity": None,
                "is_relevant": False,
                "total_results": 0,
                "embedding_calls": 0,
                "embedding_latency_ms": 0,
                "retrieval_latency_ms": 0,

                "total_latency_ms": round(
                    (time.perf_counter() - start)
                    * 1000, 2
                ),

                "results": []
            })

            return response

        # One logical Param 2 embedding call.

        embedding_start = time.perf_counter()

        query_vector = get_embedding(query)

        embedding_time = (
            time.perf_counter() - embedding_start
        ) * 1000

        search_start = time.perf_counter()

        candidates = self.vector_store.search(
            query_vector,

            top_k=len(
                self.vector_store.documents
            )
        )

        best_similarity = max(
            (
                row["similarity"]
                for row in candidates
            ),
            default=0.0
        )

        results = [
            row for row in candidates
            if row["similarity"]
            >= RELEVANCE_THRESHOLD
        ][:top_k]

        for rank, result in enumerate(results, 1):

            result["rank"] = rank

            result["similarity"] = round(
                result["similarity"], 4
            )

        retrieval_time = (
            time.perf_counter() - search_start
        ) * 1000

        response.update({

            "best_similarity": round(
                best_similarity, 4
            ),

            "is_relevant": bool(results),

            "total_results": len(results),

            "embedding_calls": 1,

            "embedding_latency_ms": round(
                embedding_time, 2
            ),

            "retrieval_latency_ms": round(
                retrieval_time, 2
            ),

            "total_latency_ms": round(
                (time.perf_counter() - start)
                * 1000, 2
            ),

            "results": results
        })

        return response
