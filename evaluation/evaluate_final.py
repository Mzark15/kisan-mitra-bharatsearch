import json
import time
import hashlib
import numpy as np

from pathlib import Path
from datetime import datetime, timezone

from backend.config import (
    ROOT_DIR,
    PARAM_MODEL,
    EMBEDDING_DIM
)

from backend.services.param_embedding import get_embedding
from backend.services.dual_index import DualIndexStore

from backend.services.triple_index import (
    TripleIndexStore,
    ENGLISH_WEIGHT,
    MULTILINGUAL_WEIGHT,
    SYMPTOM_WEIGHT,
    RELEVANCE_THRESHOLD
)

EVAL = ROOT_DIR / "evaluation"

CACHE = EVAL / "final_vector_cache"
CACHE.mkdir(exist_ok=True)

v1 = DualIndexStore()
v2 = TripleIndexStore()

queries = json.loads(
    (EVAL / "final_test_queries.json")
    .read_text(encoding="utf-8")
)

assert ENGLISH_WEIGHT == 0.10
assert MULTILINGUAL_WEIGHT == 0.30
assert SYMPTOM_WEIGHT == 0.60
assert RELEVANCE_THRESHOLD == 0.60

rows = {
    "v1": [],
    "v2": []
}

api_calls = 0
cache_hits = 0
start = time.perf_counter()


def embed(query):

    key = hashlib.sha256(
        f"{PARAM_MODEL}:{query}".encode("utf-8")
    ).hexdigest()

    path = CACHE / f"{key}.npy"

    if path.exists():

        vector = np.load(
            path,
            allow_pickle=False
        )

        if (
            vector.shape == (EMBEDDING_DIM,)
            and np.all(np.isfinite(vector))
            and np.linalg.norm(vector) > 0
        ):
            return vector, True

    vector = np.asarray(
        get_embedding(query),
        dtype=np.float32
    )

    assert vector.shape == (EMBEDDING_DIM,)
    assert np.all(np.isfinite(vector))
    assert np.linalg.norm(vector) > 0

    np.save(path, vector)

    return vector, False


def record(
    item,
    results,
    embedding_ms,
    retrieval_ms,
    cached
):

    ids = [r["id"] for r in results]
    expected = item["expected"]

    rank = (
        ids.index(expected) + 1
        if expected in ids else None
    )

    return {
        **item,
        "predicted": ids,
        "rank": rank,
        "hit_at_1": int(rank == 1),
        "recall_at_3": int(rank is not None),
        "reciprocal_rank": 1 / rank if rank else 0,
        "rejected": not ids,
        "embedding_latency_ms": embedding_ms,
        "retrieval_latency_ms": retrieval_ms,
        "total_latency_ms": embedding_ms + retrieval_ms,
        "cached": cached,
        "error": None
    }


for i, item in enumerate(queries, 1):

    try:

        t = time.perf_counter()

        vector, cached = embed(item["query"])

        embedding_ms = (
            time.perf_counter() - t
        ) * 1000

        api_calls += int(not cached)
        cache_hits += int(cached)

    except Exception as exc:

        for method in rows:
            rows[method].append({
                **item,
                "error": type(exc).__name__
            })

        print(
            f"[{i}/{len(queries)}] EMBEDDING ERROR:",
            type(exc).__name__,
            flush=True
        )

        continue

    predictions = {}

    for method in ["v1", "v2"]:

        try:

            t = time.perf_counter()

            if method == "v1":

                candidates = v1.search(
                    vector,
                    top_k=len(v1.documents),
                    english_weight=0.30
                )

                threshold = 0.55

            else:

                candidates = v2.search(
                    vector,
                    top_k=len(v2.documents)
                )

                threshold = RELEVANCE_THRESHOLD

            results = [
                r for r in candidates
                if r["similarity"] >= threshold
            ][:3]

            retrieval_ms = (
                time.perf_counter() - t
            ) * 1000

            result = record(
                item,
                results,
                embedding_ms,
                retrieval_ms,
                cached
            )

            rows[method].append(result)

            predictions[method] = result["predicted"]

        except Exception as exc:

            rows[method].append({
                **item,
                "error": type(exc).__name__
            })

            predictions[method] = "ERROR"

    print(
        f"[{i}/{len(queries)}]",
        item["language"],
        item["category"],
        "Expected:", item["expected"],
        "V1:", predictions["v1"],
        "V2:", predictions["v2"],
        "CACHE" if cached else "API",
        flush=True
    )

    (EVAL / "final_raw_results.json").write_text(
        json.dumps(
            rows,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


def summarize(records):

    positive = [
        r for r in records
        if r["type"] == "relevant"
    ]

    negative = [
        r for r in records
        if r["type"] == "irrelevant"
    ]

    successful = [
        r for r in records
        if not r.get("error")
    ]

    live = [
        r for r in successful
        if not r["cached"]
    ]

    def rate(items, key):

        if not items:
            return None

        return sum(
            r.get(key, 0) for r in items
        ) / len(items)

    def latency_stats(values):

        if not values:
            return None

        return {
            "mean_ms": round(
                float(np.mean(values)), 2
            ),
            "median_ms": round(
                float(np.median(values)), 2
            ),
            "p95_ms": round(
                float(np.percentile(values, 95)), 2
            )
        }

    return {
        "queries": len(records),
        "relevant": len(positive),
        "irrelevant": len(negative),

        "errors": sum(
            bool(r.get("error"))
            for r in records
        ),

        "hit_at_1": rate(
            positive, "hit_at_1"
        ),

        "recall_at_3": rate(
            positive, "recall_at_3"
        ),

        "mrr_at_3": rate(
            positive, "reciprocal_rank"
        ),

        "rejection_accuracy": rate(
            negative, "rejected"
        ),

        "false_rejection_rate": rate(
            positive, "rejected"
        ),

        "local_retrieval_latency": latency_stats([
            r["retrieval_latency_ms"]
            for r in successful
        ]),

        "live_total_latency": latency_stats([
            r["total_latency_ms"]
            for r in live
        ]),

        "live_latency_samples": len(live)
    }


report = {
    "timestamp": datetime.now(
        timezone.utc
    ).isoformat(),

    "model": PARAM_MODEL,

    "benchmark": "fresh_final_v1",

    "dataset_type": "synthetic_expert_review_pending",

    "successful_uncached_embeddings": api_calls,

    "cache_hits": cache_hits,

    "elapsed_seconds": round(
        time.perf_counter() - start, 2
    ),

    "configuration": {
        "v1": {
            "weights": [0.30, 0.70],
            "threshold": 0.55,
            "vectors": 55
        },
        "v2": {
            "weights": [0.10, 0.30, 0.60],
            "threshold": 0.60,
            "vectors": 143
        }
    },

    "methods": {}
}

for method, records in rows.items():

    report["methods"][method] = {
        "overall": summarize(records),

        "by_language": {
            lang: summarize([
                r for r in records
                if r["language"] == lang
            ])
            for lang in ["en", "hi", "mr", "ta"]
        },

        "by_negative_category": {
            category: summarize([
                r for r in records
                if r["category"] == category
            ])
            for category in [
                "unrelated",
                "other_crop",
                "unsupported_rice"
            ]
        },

        "by_condition": {
            f"D{i:03d}": summarize([
                r for r in records
                if r["expected"] == f"D{i:03d}"
            ])
            for i in range(1, 12)
        }
    }

(EVAL / "final_summary.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

(EVAL / "final_raw_results.json").write_text(
    json.dumps(rows, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("\nFINAL BENCHMARK RESULTS")
print("=" * 85)

print(
    f"{'Method':12}"
    f"{'Hit@1':>12}"
    f"{'Recall@3':>12}"
    f"{'MRR':>12}"
    f"{'Reject':>12}"
    f"{'Errors':>10}"
)

for method, data in report["methods"].items():

    m = data["overall"]

    print(
        f"{method:12}"
        f"{m['hit_at_1']:>12.2%}"
        f"{m['recall_at_3']:>12.2%}"
        f"{m['mrr_at_3']:>12.4f}"
        f"{m['rejection_accuracy']:>12.2%}"
        f"{m['errors']:>10}"
    )

print("\nNEGATIVE QUERY ANALYSIS")

for method, data in report["methods"].items():

    print("\n", method.upper())

    for category, metrics in (
        data["by_negative_category"].items()
    ):

        print(
            category,
            f"{metrics['rejection_accuracy']:.2%}"
        )

print("\nSuccessful uncached embeddings:", api_calls)
print("Cache hits:", cache_hits)
print("Elapsed seconds:", report["elapsed_seconds"])

print("\nResults saved to:")
print("evaluation/final_summary.json")
print("evaluation/final_raw_results.json")
