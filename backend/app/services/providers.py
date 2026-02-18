import asyncio
import time
from dataclasses import dataclass

import httpx

from app.config import Settings
from app.schemas import ProviderResult


@dataclass
class ProviderConfig:
    name: str
    url: str
    model: str
    api_key: str | None
    payload_builder: callable
    response_parser: callable
    headers_builder: callable


def estimate_token_count(text: str) -> int:
    # Simple approximation: ~0.75 words/token inverse => words * 1.33
    words = len(text.split())
    return max(1, int(words * 1.33)) if text else 0


def openai_payload(prompt: str, model: str) -> dict:
    return {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
    }


def openai_like_parse(data: dict) -> str:
    return data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()


def gemini_payload(prompt: str, model: str) -> dict:
    return {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.2}}


def gemini_parse(data: dict) -> str:
    candidates = data.get("candidates", [])
    if not candidates:
        return ""
    parts = candidates[0].get("content", {}).get("parts", [])
    return "\n".join(part.get("text", "") for part in parts).strip()


def bearer_headers(api_key: str | None) -> dict:
    return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}


def empty_headers(_: str | None) -> dict:
    return {"Content-Type": "application/json"}


class ProviderOrchestrator:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.semaphore = asyncio.Semaphore(settings.max_concurrent_requests)

    def get_provider_configs(self) -> list[ProviderConfig]:
        gemini_url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent?key={self.settings.gemini_api_key or ''}"
        )
        return [
            ProviderConfig(
                name="openai",
                url="https://api.openai.com/v1/chat/completions",
                model=self.settings.openai_model,
                api_key=self.settings.openai_api_key,
                payload_builder=openai_payload,
                response_parser=openai_like_parse,
                headers_builder=bearer_headers,
            ),
            ProviderConfig(
                name="gemini",
                url=gemini_url,
                model=self.settings.gemini_model,
                api_key=self.settings.gemini_api_key,
                payload_builder=gemini_payload,
                response_parser=gemini_parse,
                headers_builder=empty_headers,
            ),
            ProviderConfig(
                name="mistral",
                url="https://api.mistral.ai/v1/chat/completions",
                model=self.settings.mistral_model,
                api_key=self.settings.mistral_api_key,
                payload_builder=openai_payload,
                response_parser=openai_like_parse,
                headers_builder=bearer_headers,
            ),
            ProviderConfig(
                name="deepseek",
                url="https://api.deepseek.com/chat/completions",
                model=self.settings.deepseek_model,
                api_key=self.settings.deepseek_api_key,
                payload_builder=openai_payload,
                response_parser=openai_like_parse,
                headers_builder=bearer_headers,
            ),
        ]

    async def compare(self, prompt: str) -> list[ProviderResult]:
        providers = self.get_provider_configs()
        tasks = [self._call_provider(provider, prompt) for provider in providers]
        return list(await asyncio.gather(*tasks))

    async def _call_provider(self, provider: ProviderConfig, prompt: str) -> ProviderResult:
        start = time.perf_counter()

        if not provider.api_key:
            latency = round(time.perf_counter() - start, 3)
            return ProviderResult(
                provider=provider.name,
                text="",
                latency=latency,
                token_count=0,
                length=0,
                status="failed",
                error="Missing API key",
            )

        attempt = 0
        error_message = "Unknown provider error"

        while attempt <= self.settings.max_retries:
            try:
                async with self.semaphore:
                    timeout = httpx.Timeout(self.settings.request_timeout_seconds)
                    async with httpx.AsyncClient(timeout=timeout) as client:
                        response = await client.post(
                            provider.url,
                            headers=provider.headers_builder(provider.api_key),
                            json=provider.payload_builder(prompt, provider.model),
                        )
                        response.raise_for_status()
                        data = response.json()
                        text = provider.response_parser(data)

                        latency = round(time.perf_counter() - start, 3)
                        return ProviderResult(
                            provider=provider.name,
                            text=text,
                            latency=latency,
                            token_count=estimate_token_count(text),
                            length=len(text),
                            status="success",
                            error=None,
                        )
            except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.RequestError) as exc:
                error_message = str(exc)
                if attempt < self.settings.max_retries:
                    await asyncio.sleep(0.5 * (2**attempt))
                attempt += 1
            except Exception as exc:  # noqa: BLE001
                error_message = str(exc)
                break

        latency = round(time.perf_counter() - start, 3)
        return ProviderResult(
            provider=provider.name,
            text="",
            latency=latency,
            token_count=0,
            length=0,
            status="failed",
            error=error_message,
        )
