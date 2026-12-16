from fastapi import APIRouter, Request

from backend.config import (
    PARAM_MODEL,
    EMBEDDING_DIM
)

from backend.services.triple_index import (
    ENGLISH_WEIGHT,
    MULTILINGUAL_WEIGHT,
    SYMPTOM_WEIGHT,
    RELEVANCE_THRESHOLD
)

router = APIRouter()


@router.get("/health")
def health(request: Request):

    store = (
        request.app.state
        .retrieval_service.vector_store
    )

    english = len(store.english.documents)

    multilingual = len(
        store.multilingual.documents
    )

    symptoms = len(
        store.symptoms.documents
    )

    return {
        "status": "healthy",

        "application": (
            "Kisan Mitra - BharatSearch"
        ),

        "retrieval_version": "2.0",

        "embedding_model": PARAM_MODEL,

        "embedding_dimensions": EMBEDDING_DIM,

        "retrieval_method": (
            "weighted_triple_index_rrf"
        ),

        "unique_conditions": len(
            store.documents
        ),

        "indexed_documents": (
            english + multilingual + symptoms
        ),

        "english_index": english,

        "multilingual_index": multilingual,

        "symptom_index": symptoms,

        "supported_languages": [
            "English",
            "Hindi",
            "Marathi",
            "Tamil"
        ],

        "supported_crop": "Rice",

        "english_weight": ENGLISH_WEIGHT,

        "multilingual_weight": (
            MULTILINGUAL_WEIGHT
        ),

        "symptom_weight": SYMPTOM_WEIGHT,

        "relevance_threshold": (
            RELEVANCE_THRESHOLD
        ),

        "domain_guard": True,

        "vector_store": "NumPy",

        "dataset_status": "development_only"
    }
