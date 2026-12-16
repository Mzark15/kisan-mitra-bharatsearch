import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data/documents/corpus.json"

with open(PATH, encoding="utf-8") as f:
    existing = json.load(f)

records = {item["id"]: item for item in existing}

new_records = [
    {
        "id": "D007",
        "name": "Bacterial Leaf Streak",
        "category": "Bacterial disease",
        "crop": "Rice",
        "text": (
            "Rice leaves develop narrow, translucent, "
            "water-soaked streaks between the veins. "
            "These streaks gradually become yellow or brown."
        ),
        "verification_status": "development_only"
    },
    {
        "id": "D008",
        "name": "Bacterial Panicle Blight",
        "category": "Bacterial disease",
        "crop": "Rice",
        "text": (
            "Rice grains show discoloration, poor grain "
            "filling and partial sterility. Affected "
            "panicles may contain light brown grains."
        ),
        "verification_status": "development_only"
    },
    {
        "id": "D009",
        "name": "Downy Mildew",
        "category": "Oomycete disease",
        "crop": "Rice",
        "text": (
            "Rice plants may show pale yellow leaves, "
            "chlorotic streaks, distorted growth "
            "and malformed leaves."
        ),
        "verification_status": "development_only"
    },
    {
        "id": "D010",
        "name": "Rice Hispa",
        "category": "Insect pest",
        "crop": "Rice",
        "text": (
            "Rice leaves show white parallel streaks "
            "caused by scraping of leaf tissue. "
            "Leaves may become dry and damaged."
        ),
        "verification_status": "development_only"
    },
    {
        "id": "D011",
        "name": "Healthy Rice",
        "category": "Healthy crop reference",
        "crop": "Rice",
        "text": (
            "Rice plants have normally developed green "
            "leaves without visible lesions, abnormal "
            "discoloration or obvious pest damage."
        ),
        "verification_status": "development_only"
    }
]

for record in new_records:
    records[record["id"]] = record

image_folders = {
    "D001": "brown_spot",
    "D002": "blast",
    "D003": "bacterial_leaf_blight",
    "D004": "tungro",
    "D005": "dead_heart",
    "D006": None,
    "D007": "bacterial_leaf_streak",
    "D008": "bacterial_panicle_blight",
    "D009": "downy_mildew",
    "D010": "hispa",
    "D011": "normal"
}

plant_parts = {
    "D001": ["leaf", "grain"],
    "D002": ["leaf", "neck", "panicle"],
    "D003": ["leaf"],
    "D004": ["leaf", "whole plant"],
    "D005": ["stem", "central shoot", "panicle"],
    "D006": ["grain", "panicle"],
    "D007": ["leaf"],
    "D008": ["grain", "panicle"],
    "D009": ["leaf", "whole plant"],
    "D010": ["leaf"],
    "D011": ["whole plant"]
}

for disease_id, record in records.items():
    record["image_folder"] = image_folders[disease_id]
    record["affected_plant_parts"] = plant_parts[disease_id]
    record.setdefault("causes", [])
    record.setdefault("prevention", [])
    record.setdefault("management", [])
    record.setdefault("sources", [])

documents = sorted(
    records.values(),
    key=lambda item: item["id"]
)

with open(PATH, "w", encoding="utf-8") as f:
    json.dump(
        documents,
        f,
        ensure_ascii=False,
        indent=2
    )

print("Knowledge base expanded successfully!")
print("Total records:", len(documents))

for record in documents:
    print(
        record["id"],
        record["name"],
        record["image_folder"]
    )
