from backend.services.vector_store import VectorStore
from backend.services.param_embedding import get_embedding
from backend.services.keyword_search import KeywordSearch
from backend.services.hybrid_search import reciprocal_rank_fusion

store = VectorStore()
keyword = KeywordSearch(store.documents)

queries = [
    ("Brown spots on rice leaves", "D001"),
    ("Spindle shaped lesions on rice leaves", "D002"),
    ("Rice leaf tips turning yellow and dry", "D003"),
    ("Yellow orange leaves and stunted rice growth", "D004"),
    ("Central shoot of rice plant drying", "D005"),
    ("Green fungal balls on rice grains", "D006"),
    ("Water soaked streaks between leaf veins", "D007"),
    ("Discolored rice grains with poor grain filling", "D008"),
    ("Pale malformed rice leaves", "D009"),
    ("White parallel streaks on rice leaves", "D010"),
    ("Healthy green rice leaves without lesions", "D011")
]

correct = {
    "Semantic": 0,
    "BM25": 0,
    "Hybrid": 0
}

for query, expected in queries:

    vector = get_embedding(query)

    semantic = store.search(
        vector,
        top_k=len(store.documents)
    )

    keywords = keyword.search(
        query,
        top_k=len(store.documents)
    )

    hybrid = reciprocal_rank_fusion(
        semantic,
        keywords,
        top_k=3
    )

    predictions = {
        "Semantic": semantic[0]["id"],
        "BM25": keywords[0]["id"] if keywords else None,
        "Hybrid": hybrid[0]["id"] if hybrid else None
    }

    print("\n" + "-" * 60)
    print("Query:", query)
    print("Expected:", expected)

    for method, predicted in predictions.items():

        passed = predicted == expected

        correct[method] += int(passed)

        print(
            method,
            predicted,
            "PASS" if passed else "FAIL"
        )

print("\nFINAL COMPARISON")

for method, count in correct.items():

    print(
        method,
        f"{count}/{len(queries)}",
        f"{count / len(queries) * 100:.2f}%"
    )
