import json
import time
from collections import defaultdict
from pathlib import Path

from backend.services.vector_store import VectorStore
from backend.services.param_embedding import get_embedding
from backend.services.keyword_search import KeywordSearch
from backend.services.hybrid_search import reciprocal_rank_fusion

ROOT = Path(__file__).resolve().parents[1]

with open(
    ROOT / "evaluation/test_queries.json",
    encoding="utf-8"
) as f:
    queries = json.load(f)

store = VectorStore()
keyword = KeywordSearch(store.documents)

metrics = defaultdict(list)
details = []

def calculate_metrics(results, expected, latency):

    ids = [result["id"] for result in results]

    rank = (
        ids.index(expected) + 1
        if expected in ids else None
    )

    return {
        "hit_at_1": int(rank == 1),
        "recall_at_3": int(
            rank is not None and rank <= 3
        ),
        "reciprocal_rank": (
            1 / rank if rank else 0
        ),
        "latency_ms": latency
    }

for index, item in enumerate(queries, 1):

    query = item["query"]
    expected = item["expected"]
    language = item["language"]

    print(f"\n[{index}/{len(queries)}]")
    print("Language:", language)
    print("Query:", query)

    start = time.perf_counter()

    vector = get_embedding(query)

    semantic = store.search(
        vector,
        top_k=len(store.documents)
    )

    semantic_ms = (
        time.perf_counter() - start
    ) * 1000

    start = time.perf_counter()

    keywords = keyword.search(
        query,
        top_k=len(store.documents)
    )

    keyword_ms = (
        time.perf_counter() - start
    ) * 1000

    start = time.perf_counter()

    hybrid = reciprocal_rank_fusion(
        semantic,
        keywords,
        top_k=len(store.documents)
    )

    fusion_ms = (
        time.perf_counter() - start
    ) * 1000

    methods = {
        "semantic": (semantic, semantic_ms),
        "bm25": (keywords, keyword_ms),
        "hybrid": (
            hybrid,
            semantic_ms + keyword_ms + fusion_ms
        )
    }

    for method, (results, latency) in methods.items():

        scores = calculate_metrics(
            results, expected, latency
        )

        metrics[(language, method)].append(scores)
        metrics[("overall", method)].append(scores)

        details.append({
            "language": language,
            "query": query,
            "expected": expected,
            "method": method,
            "predicted": (
                results[0]["id"] if results else None
            ),
            **scores
        })

        print(
            method,
            "PASS" if scores["hit_at_1"] else "FAIL"
        )

summary = []

print("\nFINAL EVALUATION")
print("=" * 75)

for (language, method), rows in sorted(metrics.items()):

    n = len(rows)

    result = {
        "language": language,
        "method": method,
        "queries": n,
        "hit_at_1": round(
            sum(r["hit_at_1"] for r in rows) / n, 4
        ),
        "recall_at_3": round(
            sum(r["recall_at_3"] for r in rows) / n, 4
        ),
        "mrr": round(
            sum(r["reciprocal_rank"] for r in rows) / n, 4
        ),
        "average_latency_ms": round(
            sum(r["latency_ms"] for r in rows) / n, 2
        )
    }

    summary.append(result)

    print(
        f"{language:8} | "
        f"{method:9} | "
        f"Hit@1: {result['hit_at_1']:.2%} | "
        f"Recall@3: {result['recall_at_3']:.2%} | "
        f"MRR: {result['mrr']:.4f} | "
        f"{result['average_latency_ms']} ms"
    )

with open(
    ROOT / "evaluation/results.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        {
            "summary": summary,
            "details": details
        },
        f,
        ensure_ascii=False,
        indent=2
    )

print("\nResults saved to evaluation/results.json")
