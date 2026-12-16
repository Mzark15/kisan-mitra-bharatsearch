import json
from pathlib import Path
from collections import Counter

rows = json.loads(
    Path("evaluation/heldout_raw_results.json")
    .read_text(encoding="utf-8")
)

errors = [
    row for row in rows
    if row["type"] == "relevant"
    and not row.get("error")
    and row.get("rank") != 1
]

print("\nTOTAL RANKING ERRORS:", len(errors))

print("\nINCORRECT TOP-1 PREDICTIONS")

counts = Counter(
    row["predicted"][0]
    for row in errors
    if row["predicted"]
)

for condition, count in counts.most_common():
    print(condition, count)

print("\nDETAILED ERROR ANALYSIS")
print("=" * 70)

for row in errors:

    print("\nQuery:", row["query"])
    print("Language:", row["language"])
    print("Expected:", row["expected"])
    print("Returned:", row["predicted"])
    print("Expected rank:", row["rank"])
    print("Best similarity:", row["best_similarity"])

print("\nLATENCY OUTLIERS")
print("=" * 70)

successful = [
    row for row in rows
    if not row.get("error")
]

slowest = sorted(
    successful,
    key=lambda row: row["total_latency_ms"],
    reverse=True
)[:5]

for row in slowest:
    print(
        row["query_id"],
        row["language"],
        "Total:", row["total_latency_ms"],
        "Embedding:", row["embedding_latency_ms"],
        "Retrieval:", row["retrieval_latency_ms"]
    )

Path("evaluation/failure_analysis.json").write_text(
    json.dumps(errors, ensure_ascii=False, indent=2),
    encoding="utf-8"
)
