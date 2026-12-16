import json
import numpy as np

from datetime import datetime, timezone
from pathlib import Path
from backend.services.retrieval import (
    RetrievalService,
    ENGLISH_WEIGHT,
    MULTILINGUAL_WEIGHT,
    RELEVANCE_THRESHOLD
)

service = RetrievalService()

queries = json.loads(
    Path("evaluation/heldout_queries.json")
    .read_text(encoding="utf-8")
)

rows = []

for i, item in enumerate(queries, 1):

    try:
        response = service.search(
            item["query"],
            top_k=3
        )

        ids = [r["id"] for r in response["results"]]
        expected = item["expected"]

        rank = (
            ids.index(expected) + 1
            if expected in ids else None
        )

        row = {
            **item,
            "predicted": ids,
            "rank": rank,
            "hit_at_1": int(rank == 1),
            "recall_at_3": int(rank is not None),
            "reciprocal_rank": 1 / rank if rank else 0,
            "rejected": not response["is_relevant"],
            "best_similarity": response["best_similarity"],
            "embedding_latency_ms": response["embedding_latency_ms"],
            "retrieval_latency_ms": response["retrieval_latency_ms"],
            "total_latency_ms": response["total_latency_ms"],
            "error": None
        }

        passed = (
            rank == 1
            if expected is not None
            else row["rejected"]
        )

        print(
            f"[{i}/{len(queries)}] "
            f"{item['language']} | "
            f"Expected: {expected} | "
            f"Returned: {ids} | "
            f"{'PASS' if passed else 'FAIL'}",
            flush=True
        )

    except Exception as exc:
        row = {
            **item,
            "error": type(exc).__name__
        }

        print(
            f"[{i}/{len(queries)}] ERROR: "
            f"{type(exc).__name__}",
            flush=True
        )

    rows.append(row)

    Path("evaluation/heldout_raw_results.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def summarize(items):

    positives = [
        r for r in items if r["type"] == "relevant"
    ]

    negatives = [
        r for r in items if r["type"] == "irrelevant"
    ]

    successful = [
        r for r in items if not r["error"]
    ]

    latencies = [
        r["total_latency_ms"] for r in successful
    ]

    def rate(records, key):
        return (
            sum(r.get(key, 0) for r in records)
            / len(records)
            if records else None
        )

    return {
        "queries": len(items),
        "relevant_queries": len(positives),
        "irrelevant_queries": len(negatives),
        "api_errors": sum(bool(r["error"]) for r in items),
        "hit_at_1": rate(positives, "hit_at_1"),
        "recall_at_3": rate(positives, "recall_at_3"),
        "mrr_at_3": rate(positives, "reciprocal_rank"),
        "rejection_accuracy": rate(negatives, "rejected"),
        "false_rejection_rate": rate(positives, "rejected"),
        "mean_latency_ms": round(float(np.mean(latencies)), 2)
            if latencies else None,
        "median_latency_ms": round(float(np.median(latencies)), 2)
            if latencies else None,
        "p95_latency_ms": round(float(np.percentile(latencies, 95)), 2)
            if latencies else None
    }


report = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "model": "param2-embedding",
    "benchmark": "heldout_v1",
    "english_weight": ENGLISH_WEIGHT,
    "multilingual_weight": MULTILINGUAL_WEIGHT,
    "relevance_threshold": RELEVANCE_THRESHOLD,
    "overall": summarize(rows),
    "by_language": {
        lang: summarize([
            r for r in rows if r["language"] == lang
        ])
        for lang in ["en", "hi", "mr", "ta"]
    }
}

Path("evaluation/heldout_summary.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("\nFINAL EVALUATION")
print(json.dumps(report, indent=2))
