import json
import hashlib
import numpy as np

from pathlib import Path
from collections import Counter
from backend.config import ROOT_DIR, PARAM_MODEL

EVAL = ROOT_DIR / "evaluation"

queries = json.loads(
    (EVAL / "heldout_queries.json")
    .read_text(encoding="utf-8")
)

weights = [0.1, 0.3, 0.6]
folders = [
    "indexes",
    "indexes_multilingual",
    "indexes_symptoms"
]

stores = []

for folder in folders:

    path = ROOT_DIR / folder

    matrix = np.load(
        path / "embeddings.npy",
        allow_pickle=False
    ).astype(np.float64)

    metadata = json.loads(
        (path / "metadata.json")
        .read_text(encoding="utf-8")
    )

    assert metadata["model"] == PARAM_MODEL
    assert np.all(np.isfinite(matrix))

    stores.append((matrix, metadata["documents"]))


def rank_index(vector, matrix, documents):

    scores = np.clip(
        np.sum(matrix * vector, axis=1),
        -1, 1
    )

    ranked = {}

    for index in np.argsort(scores)[::-1]:

        condition = documents[index]["id"]

        if condition not in ranked:

            ranked[condition] = {
                "rank": len(ranked) + 1,
                "similarity": float(scores[index])
            }

    return ranked


prepared = []

for item in queries:

    key = hashlib.sha256(
        f"{PARAM_MODEL}:{item['query']}".encode("utf-8")
    ).hexdigest()

    path = EVAL / "query_vector_cache" / f"{key}.npy"

    if not path.exists():
        raise FileNotFoundError(path)

    vector = np.load(
        path,
        allow_pickle=False
    ).astype(np.float64)

    norm = np.linalg.norm(vector)

    assert np.isfinite(norm) and norm > 0

    vector /= norm

    fused = {}

    for weight, (matrix, documents) in zip(
        weights, stores
    ):

        ranked = rank_index(
            vector, matrix, documents
        )

        for condition, record in ranked.items():

            entry = fused.setdefault(
                condition,
                {
                    "id": condition,
                    "score": 0.0,
                    "similarity": -1.0
                }
            )

            entry["score"] += (
                weight / (60 + record["rank"])
            )

            entry["similarity"] = max(
                entry["similarity"],
                record["similarity"]
            )

    candidates = sorted(
        fused.values(),
        key=lambda x: x["score"],
        reverse=True
    )

    prepared.append((item, candidates))


thresholds = [
    0.55, 0.56, 0.57, 0.58, 0.59,
    0.60, 0.62, 0.65, 0.68, 0.70
]

report = []

for threshold in thresholds:

    hits = recalls = rejected = 0
    false_rejections = 0
    reciprocal_ranks = []
    positives = negatives = 0
    hispa_errors = 0

    for item, candidates in prepared:

        predictions = [
            row["id"]
            for row in candidates
            if row["similarity"] >= threshold
        ][:3]

        expected = item["expected"]

        if expected is None:

            negatives += 1
            rejected += int(not predictions)

            continue

        positives += 1

        rank = (
            predictions.index(expected) + 1
            if expected in predictions
            else None
        )

        hits += int(rank == 1)
        recalls += int(rank is not None)
        false_rejections += int(not predictions)

        reciprocal_ranks.append(
            1 / rank if rank else 0
        )

        hispa_errors += int(
            bool(predictions)
            and predictions[0] == "D010"
            and expected != "D010"
        )

    report.append({
        "threshold": threshold,
        "hit_at_1": hits / positives,
        "recall_at_3": recalls / positives,
        "mrr_at_3": float(np.mean(reciprocal_ranks)),
        "rejection_accuracy": rejected / negatives,
        "false_rejection_rate": false_rejections / positives,
        "hispa_errors": hispa_errors
    })


print("\nTHRESHOLD CALIBRATION")
print("=" * 95)

print(
    f"{'Threshold':>10}"
    f"{'Hit@1':>12}"
    f"{'Recall@3':>12}"
    f"{'MRR':>12}"
    f"{'Reject':>12}"
    f"{'False reject':>15}"
    f"{'Hispa':>10}"
)

for row in report:

    print(
        f"{row['threshold']:>10.2f}"
        f"{row['hit_at_1']:>12.2%}"
        f"{row['recall_at_3']:>12.2%}"
        f"{row['mrr_at_3']:>12.4f}"
        f"{row['rejection_accuracy']:>12.2%}"
        f"{row['false_rejection_rate']:>15.2%}"
        f"{row['hispa_errors']:>10}"
    )

(EVAL / "threshold_calibration.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("\nCached queries:", len(prepared))
print("Additional embedding API calls: 0")
