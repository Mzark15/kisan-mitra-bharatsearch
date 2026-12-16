import json

from fastapi import APIRouter, HTTPException
from backend.config import ROOT_DIR

router = APIRouter()

EVALUATION_DIR = ROOT_DIR / "evaluation"


def load_report(filename):

    path = EVALUATION_DIR / filename

    if not path.exists():
        raise HTTPException(
            status_code=503,
            detail=f"Evaluation report unavailable: {filename}"
        )

    with open(path, encoding="utf-8") as f:
        return json.load(f)


@router.get("/evaluation")
def evaluation():

    return {
        "application": "Kisan Mitra - BharatSearch",

        "model": "param2-embedding",

        "development_benchmark": load_report(
            "heldout_summary.json"
        ),

        "fresh_benchmark": load_report(
            "final_summary.json"
        ),

        "domain_guard_analysis": load_report(
            "domain_guard_summary.json"
        ),

        "threshold_calibration": load_report(
            "threshold_calibration.json"
        ),

        "evaluation_notes": {
            "dataset": "Synthetic multilingual queries",

            "fresh_benchmark_queries": 64,

            "domain_guard_evaluation": (
                "Post-hoc analysis of the fresh benchmark"
            ),

            "expert_review": "Pending",

            "diagnostic_validation": False,

            "purpose": (
                "Agricultural information retrieval, "
                "not confirmed disease diagnosis"
            )
        }
    }
