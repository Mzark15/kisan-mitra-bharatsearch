import json
import time
import hashlib
import numpy as np

from pathlib import Path
from collections import Counter

from backend.config import (
    ROOT_DIR,
    PARAM_MODEL,
    EMBEDDING_DIM
)

from backend.services.param_embedding import get_embedding
from backend.services.dual_index import DualIndexStore

THRESHOLD = 0.55
RRF_K = 60

EVAL_DIR = ROOT_DIR / "evaluation"
CACHE_DIR = EVAL_DIR / "query_vector_cache"
CACHE_DIR.mkdir(exist_ok=True)

baseline = DualIndexStore()


class ExperimentalStore:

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

        assert metadata["model"] == PARAM_MODEL

        assert self.embeddings.shape == (
            len(self.documents),
            EMBEDDING_DIM
        )

        assert np.all(np.isfinite(self.embeddings))

    def search(self, vector):

        vector = np.asarray(vector, dtype=np.float64)
        norm = np.linalg.norm(vector)

        if not np.isfinite(norm) or norm == 0:
            raise ValueError("Invalid query vector")

        vector = vector / norm

        scores = np.sum(
            self.embeddings * vector,
            axis=1
        )

        scores = np.clip(scores, -1, 1)

        order = np.argsort(scores)[::-1]

        results = {}

        for index in order:

            doc = self.documents[index]
            condition = doc["id"]

            if condition in results:
                continue

            results[condition] = {
                "rank": len(results) + 1,
                "similarity": float(scores[index])
            }

        return results


english = ExperimentalStore("indexes")
multilingual = ExperimentalStore("indexes_multilingual")
symptoms = ExperimentalStore("indexes_symptoms")

configs = {
    "symptom_only": (0.0, 0.0, 1.0),
    "balanced_rrf": (0.2, 0.4, 0.4),
    "symptom_focused": (0.1, 0.3, 0.6),
    "multilingual_focused": (0.1, 0.6, 0.3)
}

methods = [
    "baseline_v1",
    *configs.keys(),
    "direct_cosine"
]

queries = json.loads(
    (EVAL_DIR / "heldout_queries.json")
    .read_text(encoding="utf-8")
)

results = {name: [] for name in methods}


def cached_embedding(query):

    key = hashlib.sha256(
        f"{PARAM_MODEL}:{query}".encode("utf-8")
    ).hexdigest()

    path = CACHE_DIR / f"{key}.npy"

    if path.exists():

        vector = np.load(path, allow_pickle=False)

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


def fuse(indexes, weights, cosine=False):

    candidates = {}

    for index, weight in zip(indexes, weights):

        if weight == 0:
            continue

        for condition, item in index.items():

            entry = candidates.setdefault(
                condition,
                {
                    "id": condition,
                    "score": 0.0,
                    "similarity": -1.0
                }
            )

            entry["score"] += (
                weight / (RRF_K + item["rank"])
            )

            entry["similarity"] = max(
                entry["similarity"],
                item["similarity"]
            )

    ranking_key = "similarity" if cosine else "score"

    ranked = sorted(
        candidates.values(),
        key=lambda item: item[ranking_key],
        reverse=True
    )

    return [
        item["id"]
        for item in ranked
        if item["similarity"] >= THRESHOLD
    ][:3]


def record(item, predictions):

    expected = item["expected"]

    rank = (
        predictions.index(expected) + 1
        if expected in predictions
        else None
    )

    return {
        **item,
        "predicted": predictions,
        "rank": rank,
        "hit_at_1": int(rank == 1),
        "recall_at_3": int(rank is not None),
        "reciprocal_rank": 1 / rank if rank else 0,
        "rejected": not predictions,
        "error": None
    }


start = time.perf_counter()

api_calls = 0
cache_hits = 0

for i, item in enumerate(queries, 1):

    try:

        vector, cached = cached_embedding(item["query"])

        cache_hits += int(cached)
        api_calls += int(not cached)

        # Evaluate the actual existing V1 ranking.
        old = baseline.search(
            vector,
            top_k=len(baseline.documents),
            english_weight=0.3
        )

        predictions = {
            "baseline_v1": [
                row["id"]
                for row in old
                if row["similarity"] >= THRESHOLD
            ][:3]
        }

        indexes = [
            english.search(vector),
            multilingual.search(vector),
            symptoms.search(vector)
        ]

        for name, weights in configs.items():

            predictions[name] = fuse(
                indexes,
                weights
            )

        predictions["direct_cosine"] = fuse(
            indexes,
            (1, 1, 1),
            cosine=True
        )

        for name in methods:

            results[name].append(
                record(item, predictions[name])
            )

        print(
            f"[{i}/{len(queries)}]",
            item["language"],
            "Expected:", item["expected"],
            "V1:", predictions["baseline_v1"],
            "V2:", predictions["balanced_rrf"],
            "CACHE" if cached else "API",
            flush=True
        )

    except Exception as exc:

        for name in methods:

            results[name].append({
                **item,
                "error": type(exc).__name__
            })

        print(
            f"[{i}/{len(queries)}] ERROR:",
            type(exc).__name__,
            flush=True
        )


def summarize(rows):

    positive = [
        r for r in rows
        if r["type"] == "relevant"
    ]

    negative = [
        r for r in rows
        if r["type"] == "irrelevant"
    ]

    def rate(items, key):

        if not items:
            return None

        return sum(
            r.get(key, 0) for r in items
        ) / len(items)

    wrong_predictions = Counter(
        r["predicted"][0]
        for r in positive
        if not r.get("error")
        and r.get("rank") != 1
        and r.get("predicted")
    )

    return {
        "queries": len(rows),
        "errors": sum(
            bool(r.get("error")) for r in rows
        ),
        "hit_at_1": rate(positive, "hit_at_1"),
        "recall_at_3": rate(positive, "recall_at_3"),
        "mrr_at_3": rate(positive, "reciprocal_rank"),
        "rejection_accuracy": rate(negative, "rejected"),
        "false_rejection_rate": rate(positive, "rejected"),
        "hispa_wrong_top1": wrong_predictions.get("D010", 0),
        "wrong_top1_distribution": dict(wrong_predictions)
    }


report = {
    "model": PARAM_MODEL,
    "benchmark": "development_v2_comparison",
    "threshold": THRESHOLD,
    "successful_uncached_embeddings": api_calls,
    "cache_hits": cache_hits,
    "elapsed_seconds": round(
        time.perf_counter() - start, 2
    ),
    "methods": {}
}

for name, rows in results.items():

    report["methods"][name] = {
        "overall": summarize(rows),
        "by_language": {
            lang: summarize([
                r for r in rows
                if r["language"] == lang
            ])
            for lang in ["en", "hi", "mr", "ta"]
        },
        "by_condition": {
            f"D{i:03d}": summarize([
                r for r in rows
                if r["expected"] == f"D{i:03d}"
            ])
            for i in range(1, 12)
        }
    }

(EVAL_DIR / "v2_comparison.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

(EVAL_DIR / "v2_raw_results.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("\nRETRIEVAL COMPARISON")
print("=" * 100)

print(
    f"{'Method':25}"
    f"{'Hit@1':>10}"
    f"{'Recall@3':>12}"
    f"{'MRR':>10}"
    f"{'Reject':>10}"
    f"{'Hispa errors':>15}"
)

for name, method in report["methods"].items():

    m = method["overall"]

    print(
        f"{name:25}"
        f"{m['hit_at_1']:>10.2%}"
        f"{m['recall_at_3']:>12.2%}"
        f"{m['mrr_at_3']:>10.4f}"
        f"{m['rejection_accuracy']:>10.2%}"
        f"{m['hispa_wrong_top1']:>15}"
    )

print("\nSuccessful uncached embeddings:", api_calls)
print("Cache hits:", cache_hits)
print("Elapsed seconds:", report["elapsed_seconds"])
