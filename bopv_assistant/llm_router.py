"""Router de LLM con cadena de respaldo sobre APIs compatibles con OpenAI.

Cada rol (answer, eval) tiene una cadena ordenada de proveedores. Se salta los que no tienen clave
y pasa al siguiente ante 429, 5xx, timeout o respuesta vacía. Cada intento queda en la traza.
"""
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

import httpx
from dotenv import load_dotenv

from . import trace

load_dotenv()

RETRYABLE = {408, 409, 425, 429, 500, 502, 503, 504}
COOLDOWN_SECONDS = 60


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    key_env: str
    model_env: str
    default_model: str

    @property
    def api_key(self) -> str | None:
        return os.environ.get(self.key_env) or None

    @property
    def model(self) -> str:
        return os.environ.get(self.model_env) or self.default_model


# Los modelos por defecto salen de la investigación del 2026-10-19 y pueden haber cambiado:
# se sobrescriben con la variable *_MODEL de .env sin tocar el código.
PROVIDERS = {
    "groq": Provider("groq", "https://api.groq.com/openai/v1", "GROQ_API_KEY", "GROQ_MODEL", "openai/gpt-oss-120b"),
    "nvidia": Provider("nvidia", "https://integrate.api.nvidia.com/v1", "NVIDIA_API_KEY", "NVIDIA_MODEL", "openai/gpt-oss-120b"),
    "gemini": Provider("gemini", "https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY", "GEMINI_MODEL", "gemini-2.5-flash"),
    "cerebras": Provider("cerebras", "https://api.cerebras.ai/v1", "CEREBRAS_API_KEY", "CEREBRAS_MODEL", "gpt-oss-120b"),
}

CHAINS = {
    "answer": ["groq", "nvidia", "gemini"],
    "eval": ["cerebras", "groq", "gemini"],
}


class AllProvidersFailed(RuntimeError):
    def __init__(self, role: str, attempts: list[dict]):
        self.attempts = attempts
        detail = "; ".join(f"{a['provider']}: {a['error']}" for a in attempts) or "ningún proveedor con clave"
        super().__init__(f"Todos los proveedores fallaron para '{role}' ({detail})")


@dataclass
class LLMResult:
    text: str
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: int
    attempts: list[dict] = field(default_factory=list)


class LLMRouter:
    def __init__(self, chains: dict[str, list[str]] | None = None, providers: dict[str, Provider] | None = None,
                 client: httpx.Client | None = None, trace_dir: Path | None = None, timeout: float = 60):
        self.chains = chains or CHAINS
        self.providers = providers or PROVIDERS
        self.client = client or httpx.Client(timeout=timeout)
        self.trace_dir = trace_dir
        self._cooldown_until: dict[str, float] = {}

    def complete(self, role: str, messages: list[dict], *, agent: str, run_id: str | None = None,
                 max_tokens: int = 1024, temperature: float = 0.0) -> LLMResult:
        run_id = run_id or trace.new_run_id()
        attempts: list[dict] = []
        for name in self.chains[role]:
            provider = self.providers[name]
            if not provider.api_key:
                continue
            if self._cooldown_until.get(name, 0) > time.monotonic():
                attempts.append({"provider": name, "error": "en enfriamiento tras un fallo reciente"})
                continue
            started = time.monotonic()
            try:
                result = self._call(provider, messages, max_tokens, temperature)
            except _CallFailed as exc:
                latency = int((time.monotonic() - started) * 1000)
                attempts.append({"provider": name, "error": exc.reason})
                self._cooldown_until[name] = time.monotonic() + (exc.retry_after or COOLDOWN_SECONDS)
                trace.emit(run_id, agent, "llm_call", self.trace_dir, role=role, provider=name, model=provider.model,
                           status="error", error=exc.reason, latency_ms=latency, attempt=len(attempts))
                continue
            result.latency_ms = int((time.monotonic() - started) * 1000)
            result.attempts = attempts
            trace.emit(run_id, agent, "llm_call", self.trace_dir, role=role, provider=name, model=result.model,
                       status="ok" if not attempts else "fallback", error=None, latency_ms=result.latency_ms,
                       prompt_tokens=result.prompt_tokens, completion_tokens=result.completion_tokens,
                       attempt=len(attempts) + 1)
            return result
        raise AllProvidersFailed(role, attempts)

    def _call(self, provider: Provider, messages: list[dict], max_tokens: int, temperature: float) -> LLMResult:
        try:
            response = self.client.post(
                f"{provider.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {provider.api_key}"},
                json={"model": provider.model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature},
            )
        except httpx.HTTPError as exc:
            raise _CallFailed(f"{type(exc).__name__}") from exc
        if response.status_code in RETRYABLE:
            retry_after = response.headers.get("retry-after", "")
            raise _CallFailed(f"HTTP {response.status_code}", float(retry_after) if retry_after.isdigit() else None)
        if response.status_code >= 400:
            raise _CallFailed(f"HTTP {response.status_code}", COOLDOWN_SECONDS * 10)
        data = response.json()
        text = (data.get("choices") or [{}])[0].get("message", {}).get("content") or ""
        if not text.strip():
            raise _CallFailed("respuesta vacía")
        usage = data.get("usage") or {}
        return LLMResult(text=text, provider=provider.name, model=data.get("model") or provider.model,
                         prompt_tokens=usage.get("prompt_tokens", 0), completion_tokens=usage.get("completion_tokens", 0),
                         latency_ms=0)


class _CallFailed(Exception):
    def __init__(self, reason: str, retry_after: float | None = None):
        super().__init__(reason)
        self.reason = reason
        self.retry_after = retry_after
