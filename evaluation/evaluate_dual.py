import json
import time
from collections import defaultdict

from backend.config import ROOT_DIR
from backend.services.dual_index import DualIndexStore
from backend.services.param_embedding import get_embedding

store = DualIndexStore()

with open(
    ROOT_DIR / "evaluation/test_queries.json",
    encoding="utf-8"
) as f:
    queries = json.load(f)

metrics = defaultdict(list)

for i, item in enumerate(queries, 1):

    start = time.perf_counter()

    vector = get_embedding(item["query"])

    embedding_ms = (
        time.perf_counter() - start
    ) * 1000

    print(f"\n[{i}/{len(queries)}]")
    print("Query:", item["query"])
    print("Expected:", item["expected"])

    for weight in [0.3, 0.5, 0.7]:

        start = time.perf_counter()

        results = store.search(
            vector,
            top_k=len(store.documents),
            english_weight=weight
        )

        latency = embedding_ms + (
            time.perf_counter() - start
        ) * 1000

        ids = [r["id"] for r in results]

        rank = (
            ids.index(item["expected"]) + 1
            if item["expected"] in ids else None
        )

        row = {
            "hit": int(rank == 1),
            "recall": int(
                rank is not None and rank <= 3
            ),
            "rr": 1 / rank if rank else 0,
            "latency": latency
        }

        metrics[(item["language"], weight)].append(row)
        metrics[("overall", weight)].append(row)

        print(
            f"English weight: {weight} |",
            f"Predicted: {ids[0]} |",
            f"Expected rank: {rank} |",
            "PASS" if rank == 1 else "FAIL"
        )

print("\nFINAL DUAL INDEX EVALUATION")
print("=" * 80)

summary = []

for (lang, weight), rows in sorted(metrics.items()):

    n = len(rows)

    result = {
        "language": lang,
        "english_weight": weight,
        "multilingual_weight": round(1 - weight, 2),
        "queries": n,
        "hit_at_1": sum(r["hit"] for r in rows) / n,
        "recall_at_3": sum(r["recall"] for r in rows) / n,
        "mrr": sum(r["rr"] for r in rows) / n,
        "average_latency_ms": round(
            sum(r["latency"] for r in rows) / n, 2
        )
    }

    summary.append(result)

    print(
        f"{lang:8} | "
        f"EN: {weight:.1f} | "
        f"Hit@1: {result['hit_at_1']:.2%} | "
        f"Recall@3: {result['recall_at_3']:.2%} | "
        f"MRR: {result['mrr']:.4f} | "
        f"{result['average_latency_ms']} ms"
    )

with open(
    ROOT_DIR / "evaluation/dual_index_results.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(summary, f, indent=2)

print("\nDual-index evaluation saved.")
