"""Prueba cada proveedor con clave por separado y muestra modelo, latencia, tokens o el error."""
from .llm_router import PROVIDERS, AllProvidersFailed, LLMRouter

MESSAGES = [{"role": "user", "content": "Responde solo con la palabra: ok"}]


def main() -> None:
    configured = [p for p in PROVIDERS.values() if p.api_key]
    if not configured:
        print("Ningún proveedor tiene clave. Copia .env.example a .env y rellena al menos una.")
        return
    for provider in PROVIDERS.values():
        if not provider.api_key:
            print(f"{provider.name:9} sin clave, se omite")
            continue
        router = LLMRouter(chains={"smoke": [provider.name]})
        try:
            result = router.complete("smoke", MESSAGES, agent="smoke", max_tokens=200)
            print(f"{provider.name:9} OK  modelo={result.model}  {result.latency_ms} ms  "
                  f"tokens={result.prompt_tokens}+{result.completion_tokens}  respuesta={result.text.strip()[:40]!r}")
        except AllProvidersFailed as exc:
            print(f"{provider.name:9} FALLO  modelo={provider.model}  {exc.attempts[-1]['error'] if exc.attempts else exc}")


if __name__ == "__main__":
    main()
