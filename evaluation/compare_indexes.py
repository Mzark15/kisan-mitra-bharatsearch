import json
from collections import defaultdict

from backend.config import ROOT_DIR
from backend.services.vector_store import VectorStore
from backend.services.multilingual_store import MultilingualStore
from backend.services.param_embedding import get_embedding

english = VectorStore()
multilingual = MultilingualStore()

with open(
    ROOT_DIR / "evaluation/test_queries.json",
    encoding="utf-8"
) as f:
    queries = json.load(f)

metrics = defaultdict(list)

for i, item in enumerate(queries, 1):

    vector = get_embedding(item["query"])

    methods = {
        "english_index": english.search(
            vector, top_k=11
        ),
        "multilingual_index": multilingual.search(
            vector, top_k=11
        )
    }

    print(f"\n[{i}/{len(queries)}]")
    print("Query:", item["query"])
    print("Expected:", item["expected"])

    for method, results in methods.items():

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
            "rr": 1 / rank if rank else 0
        }

        metrics[(item["language"], method)].append(row)
        metrics[("overall", method)].append(row)

        print(
            method,
            "Predicted:", ids[0] if ids else None,
            "Rank:", rank,
            "PASS" if rank == 1 else "FAIL"
        )

print("\nFINAL COMPARISON")
print("=" * 75)

summary = []

for (lang, method), rows in sorted(metrics.items()):

    n = len(rows)

    hit = sum(r["hit"] for r in rows) / n
    recall = sum(r["recall"] for r in rows) / n
    mrr = sum(r["rr"] for r in rows) / n

    print(
        f"{lang:8} | {method:20} | "
        f"Hit@1: {hit:.2%} | "
        f"Recall@3: {recall:.2%} | "
        f"MRR: {mrr:.4f}"
    )

    summary.append({
        "language": lang,
        "method": method,
        "queries": n,
        "hit_at_1": hit,
        "recall_at_3": recall,
        "mrr": mrr
    })

with open(
    ROOT_DIR / "evaluation/index_comparison.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(summary, f, indent=2)

print("\nComparison results saved.")
