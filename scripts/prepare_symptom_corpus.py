import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

source = ROOT / "data/documents/corpus_multilingual.json"

documents = json.loads(
    source.read_text(encoding="utf-8")
)

records = []

for doc in documents:

    representations = [
        doc["text"],
        f"{doc['name']}. {doc['text']}"
    ]

    for number, text in enumerate(representations, 1):

        records.append({
            "id": doc["id"],
            "document_id": (
                f"{doc['id']}_{doc['language']}_S{number}"
            ),
            "name": doc["name"],
            "language": doc["language"],
            "text": text,
            "verification_status": "development_only"
        })

output = ROOT / "data/documents/corpus_symptoms.json"

output.write_text(
    json.dumps(records, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("Symptom corpus created")
print("Total records:", len(records))
print("Unique conditions:", len({
    r["id"] for r in records
}))
print("Languages:", sorted({
    r["language"] for r in records
}))

assert len(records) == 88
