import json
from collections import defaultdict

from backend.services.domain_guard import (
    validate_domain
)

with open(
    "evaluation/final_raw_results.json",
    encoding="utf-8"
) as f:
    records = json.load(f)["v2"]

positive = 0
negative = 0
hits = 0
recalls = 0
rr = 0
rejected = 0
false_rejected = 0
blocked = 0
errors = 0

categories = defaultdict(
    lambda: {"total": 0, "rejected": 0}
)

output = []

for row in records:

    guard = validate_domain(row["query"])

    if row.get("error"):
        errors += 1

    if not guard["allowed"]:
        blocked += 1
        predictions = []
    else:
        predictions = row.get("predicted", [])

    expected = row["expected"]

    rank = (
        predictions.index(expected) + 1
        if expected in predictions
        else None
    )

    if expected is None:

        negative += 1
        rejected += int(not predictions)

        category = row["category"]

        categories[category]["total"] += 1

        categories[category]["rejected"] += int(
            not predictions
        )

    else:

        positive += 1

        hits += int(rank == 1)
        recalls += int(rank is not None)

        rr += 1 / rank if rank else 0

        false_rejected += int(not predictions)

    output.append({
        **row,
        "original_predictions": row.get(
            "predicted", []
        ),
        "guard": guard,
        "guarded_predictions": predictions,
        "guarded_rank": rank
    })

report = {
    "benchmark": "posthoc_domain_guard_analysis",
    "total_queries": len(records),
    "hit_at_1": hits / positive,
    "recall_at_3": recalls / positive,
    "mrr_at_3": rr / positive,
    "rejection_accuracy": rejected / negative,
    "false_rejection_rate": (
        false_rejected / positive
    ),
    "guard_blocked_queries": blocked,
    "errors": errors,
    "additional_api_calls": 0,
    "categories": dict(categories)
}

print("\nDOMAIN GUARD EVALUATION")
print("=" * 65)

print("Total queries:", len(records))
print("Hit@1:", f"{hits / positive:.2%}")
print("Recall@3:", f"{recalls / positive:.2%}")
print("MRR@3:", round(rr / positive, 4))

print(
    "Out-of-scope rejection:",
    f"{rejected / negative:.2%}"
)

print(
    "False rejection:",
    f"{false_rejected / positive:.2%}"
)

print("Guard blocked queries:", blocked)
print("Additional API calls: 0")

print("\nCATEGORY ANALYSIS")

for category, counts in categories.items():

    print(
        category,
        f"{counts['rejected']}/{counts['total']}"
    )

with open(
    "evaluation/domain_guard_summary.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(report, f, indent=2)

with open(
    "evaluation/domain_guard_raw.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        output,
        f,
        ensure_ascii=False,
        indent=2
    )
