from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.routes import health, search
from backend.services.retrieval import RetrievalService


@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.retrieval_service = RetrievalService()

    print("BharatSearch backend initialized")

    yield


app = FastAPI(
    title="Kisan Mitra - BharatSearch",
    description=(
        "Multilingual agricultural semantic search "
        "powered by BharatGen Param 2"
    ),
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(
    health.router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    search.router,
    prefix="/api/v1",
    tags=["Semantic Search"]
)


@app.get("/")
def root():

    return {
        "application": "Kisan Mitra - BharatSearch",
        "status": "running",
        "documentation": "/docs"
    }

from fastapi.staticfiles import StaticFiles
from backend.config import ROOT_DIR

app.mount(
    "/app",
    StaticFiles(
        directory=str(ROOT_DIR / "frontend"),
        html=True
    ),
    name="frontend"
)


from backend.routes import evaluation

app.include_router(
    evaluation.router,
    prefix="/api/v1",
    tags=["Evaluation"]
)
