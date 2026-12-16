import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/documents"

with open(DATA / "corpus.json", encoding="utf-8") as f:
    documents = json.load(f)

with open(DATA / "translations.json", encoding="utf-8") as f:
    translations = json.load(f)

multilingual = []

for document in documents:

    disease_id = document["id"]

    english = document.copy()
    english["language"] = "en"
    english["document_id"] = f"{disease_id}_en"

    multilingual.append(english)

    for language in ["hi", "mr", "ta"]:

        name, category, description = (
            translations[disease_id][language]
        )

        record = document.copy()

        record.update({
            "document_id": f"{disease_id}_{language}",
            "language": language,
            "name": name,
            "category": category,
            "text": description,
            "canonical_name": document["name"]
        })

        multilingual.append(record)

with open(
    DATA / "corpus_multilingual.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        multilingual,
        f,
        ensure_ascii=False,
        indent=2
    )

print("Multilingual corpus created.")
print("Total records:", len(multilingual))
print("Unique conditions:",
      len({d["id"] for d in multilingual}))

print("\nLanguage distribution:")

for lang, count in Counter(
    d["language"] for d in multilingual
).items():
    print(lang, count)
