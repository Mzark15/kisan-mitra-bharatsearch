import json

from backend.config import ROOT_DIR

KNOWLEDGE_PATH = (
    ROOT_DIR / "data/knowledge/rice_knowledge.json"
)

with open(KNOWLEDGE_PATH, encoding="utf-8") as f:
    KNOWLEDGE = json.load(f)


def get_knowledge(condition_id):

    record = KNOWLEDGE.get(condition_id)

    if record is None:
        return {
            "status": "pending",
            "cause": "",
            "prevention": [],
            "management": [],
            "sources": []
        }

    return {
        "status": "source_referenced",
        **record
    }
