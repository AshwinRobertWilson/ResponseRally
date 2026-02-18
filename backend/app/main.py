from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.schemas import CompareRequest, CompareResponse
from app.services.providers import ProviderOrchestrator

app = FastAPI(title="ResponseRally API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/compare", response_model=CompareResponse)
async def compare(req: CompareRequest) -> CompareResponse:
    settings = get_settings()
    orchestrator = ProviderOrchestrator(settings)
    results = await orchestrator.compare(req.prompt)
    return CompareResponse(prompt=req.prompt, results=results)
