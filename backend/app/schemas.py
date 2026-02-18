from typing import Literal

from pydantic import BaseModel, Field


class CompareRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=10000)


class ProviderResult(BaseModel):
    provider: str
    text: str
    latency: float
    token_count: int
    length: int
    status: Literal["success", "failed"]
    error: str | None = None


class CompareResponse(BaseModel):
    prompt: str
    results: list[ProviderResult]
