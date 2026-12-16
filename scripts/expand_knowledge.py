import json
from pathlib import Path

path = Path("data/knowledge/rice_knowledge.json")

knowledge = json.loads(path.read_text(encoding="utf-8"))

IRRI = {
    "title": "IRRI - Rice Diseases",
    "url": "https://www.knowledgebank.irri.org/step-by-step-production/growth/pests-and-diseases/diseases"
}

TNAU = {
    "title": "TNAU - Rice Crop Protection",
    "url": "https://www.agritech.tnau.ac.in/expert_system/paddy/cpdiseases.html"
}

knowledge.update({
    "D004": {
        "cause": "Rice tungro viruses transmitted by leafhoppers.",
        "prevention": [
            "Use locally recommended resistant varieties.",
            "Monitor leafhopper populations."
        ],
        "management": [
            "Inspect affected plants for yellow-orange leaves and reduced growth.",
            "Consult an agricultural extension officer."
        ],
        "sources": [IRRI, TNAU]
    },
    "D005": {
        "cause": "Stem borer larvae feeding inside rice stems.",
        "prevention": [
            "Inspect fields regularly for insect damage.",
            "Follow locally recommended integrated pest management practices."
        ],
        "management": [
            "Check drying central shoots for signs of stem borer damage.",
            "Seek expert advice before applying insecticides."
        ],
        "sources": [{
            "title": "IRRI - Safeguarding Plant Health",
            "url": "https://ricetoday.irri.org/wp-content/uploads/2025/05/Safeguarding-Plant-Health-for-Sustainable-Rice-V2.pdf"
        }]
    },
    "D006": {
        "cause": "Fungal infection affecting developing rice grains.",
        "prevention": [
            "Monitor the crop during flowering.",
            "Follow locally recommended crop nutrition practices."
        ],
        "management": [
            "Inspect panicles for abnormal fungal balls.",
            "Consult a plant health specialist."
        ],
        "sources": [IRRI, TNAU]
    },
    "D007": {
        "cause": "Bacterial infection affecting rice leaf tissue.",
        "prevention": [
            "Use healthy planting material.",
            "Monitor fields for early symptoms."
        ],
        "management": [
            "Inspect narrow streaks between leaf veins.",
            "Seek confirmation from an agricultural specialist."
        ],
        "sources": [IRRI, TNAU]
    },
    "D008": {
        "cause": "Possible bacterial infection affecting developing rice grains.",
        "prevention": [
            "Monitor crop health during flowering."
        ],
        "management": [
            "Seek expert confirmation because grain discoloration has multiple possible causes."
        ],
        "sources": [],
        "status": "pending_review"
    },
    "D009": {
        "cause": "Possible oomycete infection. Confirmation is required.",
        "prevention": [
            "Monitor abnormal leaf development."
        ],
        "management": [
            "Consult a plant pathology specialist."
        ],
        "sources": [],
        "status": "pending_review"
    },
    "D010": {
        "cause": "Feeding damage associated with rice hispa insects.",
        "prevention": [
            "Monitor leaves regularly for insect damage."
        ],
        "management": [
            "Inspect leaves for scraping damage.",
            "Seek locally appropriate pest management advice."
        ],
        "sources": [],
        "status": "pending_review"
    },
    "D011": {
        "cause": "No obvious abnormal symptoms in the reference description.",
        "prevention": [
            "Maintain balanced crop nutrition.",
            "Monitor crop health regularly."
        ],
        "management": [
            "Continue routine crop monitoring.",
            "Absence of visible symptoms does not guarantee disease-free plants."
        ],
        "sources": [],
        "status": "reference_only"
    }
})

for record in knowledge.values():
    record["expert_review"] = "pending"

path.write_text(
    json.dumps(knowledge, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("Knowledge records:", len(knowledge))

for condition_id, record in knowledge.items():
    print(
        condition_id,
        "| Sources:", len(record["sources"]),
        "| Review:", record["expert_review"]
    )
