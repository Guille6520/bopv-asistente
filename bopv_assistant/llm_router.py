"""Router de LLM con cadena de respaldo sobre APIs compatibles con OpenAI.

Cada rol (answer, eval) tiene una cadena ordenada de proveedores; cada proveedor puede tener varios
modelos y varias claves. Se salta lo que no tiene clave y pasa al siguiente ante 429, 5xx, timeout,
modelo retirado o respuesta vacía. Cada intento queda en la traza.
"""
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

import httpx
from dotenv import load_dotenv

from . import trace

load_dotenv()

COOLDOWN_SECONDS = 60
TRANSIENT_COOLDOWN_SECONDS = 10  # un timeout o un 5xx puntual no debe apagar el modelo durante un minuto
LONG_COOLDOWN_SECONDS = 600
EMPTY_REPLY_COOLDOWN_SECONDS = 5  # una respuesta vacía suele ser tope de tokens (razonamiento), no un modelo caído
MAX_WAIT_SECONDS = 30
DEFAULT_TIMEOUT = 45


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    key_env: str
    model_env: str
    default_model: str

    @property
    def api_keys(self) -> list[str]:
        """Claves en orden: *_API_KEYS (separadas por comas) o, si no existe, *_API_KEY."""
        raw = os.environ.get(self.key_env + "S") or os.environ.get(self.key_env) or ""
        return [key.strip() for key in raw.split(",") if key.strip()]

    @property
    def model(self) -> str:
        return os.environ.get(self.model_env) or self.default_model

    def models_for(self, role: str | None = None) -> list[str]:
        """Modelos en orden de preferencia: *_MODELS_<ROL>, luego *_MODELS, luego el modelo único."""
        for var in ([f"{self.model_env}S_{role.upper()}"] if role else []) + [self.model_env + "S"]:
            listed = [name.strip() for name in os.environ.get(var, "").split(",") if name.strip()]
            if listed:
                return listed
        return [self.model]

    @property
    def models(self) -> list[str]:
        return self.models_for()

    def params_for(self, model: str) -> dict:
        """Parámetros extra del cuerpo de la petición para un modelo, desde *_MODEL_PARAMS (JSON {modelo: {…}}).

        Sirven para apagar o limitar el razonamiento (p. ej. chat_template_kwargs.enable_thinking=false), que en las
        capas gratuitas gasta el tope de tokens y deja respuestas vacías.
        """
        raw = os.environ.get(self.model_env + "_PARAMS", "")
        try:
            extra = json.loads(raw)[model] if raw else {}
        except (ValueError, KeyError, TypeError):
            return {}
        return extra if isinstance(extra, dict) else {}


# Para añadir otro proveedor compatible con OpenAI basta una línea aquí y su nombre en CHAINS; sus claves y modelos
# se leen de <CLAVE>S y <MODELO>S en .env. El modelo por defecto puede retirarse (ya ha pasado con varios modelos gratuitos
# de NVIDIA): se sobrescribe con NVIDIA_MODELS en .env sin tocar el código.
PROVIDERS = {
    "nvidia": Provider("nvidia", "https://integrate.api.nvidia.com/v1", "NVIDIA_API_KEY", "NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b"),
}

CHAINS = {
    "answer": ["nvidia"],
    "eval": ["nvidia"],
}


def is_outage(status: int, body: str) -> bool:
    """NVIDIA avisa de que un modelo está caído con un 400 («DEGRADED function cannot be invoked»), el mismo código con el que
    rechaza un texto. Hay que mirar el cuerpo: una caída se trata como un 503."""
    return status == 400 and "DEGRADED" in body


class AllProvidersFailed(RuntimeError):
    def __init__(self, role: str, attempts: list[dict], cooling: bool = False):
        self.attempts = attempts
        detail = "; ".join(f"{a['provider']}/{a.get('model', '?')}: {a['error']}" for a in attempts) \
            or ("todos los modelos están en enfriamiento tras fallos recientes" if cooling else "ningún proveedor con clave")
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


class _CallFailed(Exception):
    """scope='key': el fallo es de esa clave (límite, credencial); scope='model': de ese modelo en general;
    scope='call': de esa llamada concreta (una petición mal formada o rechazada): no enfría nada."""

    def __init__(self, reason: str, scope: str, cooldown: float | None = None):
        super().__init__(reason)
        self.reason = reason
        self.scope = scope
        self.cooldown = cooldown


class LLMRouter:
    def __init__(self, chains: dict[str, list[str]] | None = None, providers: dict[str, Provider] | None = None,
                 client: httpx.Client | None = None, trace_dir: Path | None = None, timeout: float = DEFAULT_TIMEOUT):
        self.chains = chains or CHAINS
        self.providers = providers or PROVIDERS
        self.client = client or httpx.Client(timeout=timeout)
        self.trace_dir = trace_dir
        self._cooldown_until: dict[tuple[str, str, int | None], float] = {}

    def complete(self, role: str, messages: list[dict], *, agent: str, run_id: str | None = None,
                 max_tokens: int = 1024, temperature: float = 0.0, extra: dict | None = None,
                 timeout: float | None = None) -> LLMResult:
        """extra: parámetros del cuerpo solo para esta llamada; pisan a los del modelo (NVIDIA_MODEL_PARAMS).
        timeout: segundos máximos de esta llamada (si no se indica, el del cliente)."""
        run_id = run_id or trace.new_run_id()
        attempts: list[dict] = []
        result, wait = self._pass(role, messages, agent, run_id, max_tokens, temperature, attempts, extra, timeout)
        if result is None and wait is not None and wait <= MAX_WAIT_SECONDS:
            # Todo lo disponible está enfriándose (límites de velocidad): esperar un poco sale mejor que fallar al instante.
            time.sleep(wait + 0.2)
            result, _ = self._pass(role, messages, agent, run_id, max_tokens, temperature, attempts, extra, timeout)
        if result is None:
            raise AllProvidersFailed(role, attempts, cooling=wait is not None)
        return result

    def _pass(self, role, messages, agent, run_id, max_tokens, temperature, attempts, extra=None, timeout=None):
        """Recorre la cadena una vez. Devuelve (resultado o None, segundos hasta que acabe el primer enfriamiento
        encontrado, o None si no se saltó nada por estar enfriándose)."""
        soonest: float | None = None
        for name in self.chains[role]:
            provider = self.providers[name]
            keys = provider.api_keys
            for model in provider.models_for(role):
                for index, key in enumerate(keys):
                    remaining = self._cooling(name, model, index)
                    if remaining > 0:
                        soonest = remaining if soonest is None else min(soonest, remaining)
                        continue
                    started = time.monotonic()
                    try:
                        result = self._call(provider, model, key, messages, max_tokens, temperature, extra, timeout)
                    except _CallFailed as exc:
                        latency = int((time.monotonic() - started) * 1000)
                        attempts.append({"provider": name, "model": model, "error": exc.reason})
                        self._cool(name, model, index, exc)
                        trace.emit(run_id, agent, "llm_call", self.trace_dir, role=role, provider=name, model=model,
                                   status="error", error=exc.reason, latency_ms=latency, attempt=len(attempts))
                        if exc.scope == "model":
                            break
                        continue
                    result.latency_ms = int((time.monotonic() - started) * 1000)
                    result.attempts = list(attempts)
                    trace.emit(run_id, agent, "llm_call", self.trace_dir, role=role, provider=name, model=model,
                               served_model=result.model if result.model != model else None,  # NVIDIA responde a veces con un alias: contarlo aparte partía en dos los aciertos y los fallos del mismo modelo
                               status="ok" if not attempts else "fallback", error=None, latency_ms=result.latency_ms,
                               prompt_tokens=result.prompt_tokens, completion_tokens=result.completion_tokens,
                               attempt=len(attempts) + 1)
                    return result, soonest
        return None, soonest

    def _cooling(self, name: str, model: str, index: int) -> float:
        """Segundos que quedan de enfriamiento para esta combinación (0 si está disponible)."""
        now = time.monotonic()
        until = max(self._cooldown_until.get((name, model, None), 0), self._cooldown_until.get((name, model, index), 0))
        return max(0.0, until - now)

    def _cool(self, name: str, model: str, index: int, exc: _CallFailed) -> None:
        if exc.scope == "call":
            return
        until = time.monotonic() + (exc.cooldown or COOLDOWN_SECONDS)
        self._cooldown_until[(name, model, None if exc.scope == "model" else index)] = until

    def _call(self, provider: Provider, model: str, key: str, messages: list[dict], max_tokens: int,
              temperature: float, extra: dict | None = None, timeout: float | None = None) -> LLMResult:
        try:
            response = self.client.post(
                f"{provider.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature,
                      **provider.params_for(model), **(extra or {})},
                **({"timeout": timeout} if timeout else {}),
            )
        except httpx.HTTPError as exc:
            raise _CallFailed(type(exc).__name__, "model", TRANSIENT_COOLDOWN_SECONDS) from exc
        status = response.status_code
        if status == 429:
            retry_after = response.headers.get("retry-after", "")
            raise _CallFailed("HTTP 429", "key", max(1.0, float(retry_after)) if retry_after.isdigit() else None)  # «Retry-After: 0» es «ya», no «un minuto»
        if status in (401, 403):
            raise _CallFailed(f"HTTP {status}", "key", LONG_COOLDOWN_SECONDS)
        if status in (404, 410):
            raise _CallFailed(f"HTTP {status}", "model", LONG_COOLDOWN_SECONDS)
        if status >= 500 or is_outage(status, response.text):
            raise _CallFailed(f"HTTP {status}", "model", TRANSIENT_COOLDOWN_SECONDS)
        if status >= 400:  # petición rechazada (p. ej. 400 por filtro de contenido): fallo de esa llamada, no del modelo
            raise _CallFailed(f"HTTP {status}", "call")
        try:
            data = response.json()
            text = ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
        except (ValueError, AttributeError, TypeError, IndexError):
            # Un cuerpo que no es JSON o con otra forma cuenta como fallo del modelo (se prueba el siguiente), no como excepción.
            raise _CallFailed("respuesta no válida", "model") from None
        if not isinstance(text, str) or not text.strip():  # contenido vacío o con otra forma (p. ej. una lista de partes)
            raise _CallFailed("respuesta vacía", "model", EMPTY_REPLY_COOLDOWN_SECONDS)
        usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
        return LLMResult(text=text, provider=provider.name, model=data.get("model") or model,
                         prompt_tokens=usage.get("prompt_tokens", 0), completion_tokens=usage.get("completion_tokens", 0),
                         latency_ms=0)
