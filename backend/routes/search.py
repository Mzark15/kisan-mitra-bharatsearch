from backend.services.rate_limiter import search_limiter
import httpx

from fastapi import (
    APIRouter,
    HTTPException,
    Request
)

from backend.schemas import SearchRequest

from backend.services.knowledge import (
    get_knowledge
)

router = APIRouter()


@router.post("/search")
def search(
    payload: SearchRequest,
    request: Request
):

    query = payload.query.strip()

    if len(query) < 2:

        raise HTTPException(
            status_code=400,
            detail="Please enter a valid symptom."
        )

    service = request.app.state.retrieval_service

    try:

        client_id = (
            request.client.host
            if request.client
            else "unknown"
        )

        with search_limiter.protect(client_id):
            response = service.search(
                query=query,
                top_k=payload.top_k
            )

    except httpx.HTTPError:

        raise HTTPException(
            status_code=503,

            detail=(
                "Embedding service temporarily "
                "unavailable. Please try again."
            )
        )

    response["dataset_status"] = "development_only"

    response["disclaimer"] = (
        "Search results are informational "
        "and do not constitute a confirmed diagnosis."
    )

    guard = response["domain_validation"]

    if not guard["allowed"]:

        response["message"] = guard["message"]

    elif response["is_relevant"]:

        response["message"] = (
            "Potentially relevant agricultural "
            "conditions found."
        )

    else:

        response["message"] = (
            "No sufficiently relevant agricultural "
            "information found. Please describe "
            "your rice crop symptoms."
        )

    for result in response["results"]:

        result["knowledge"] = get_knowledge(
            result["id"]
        )

    return response
