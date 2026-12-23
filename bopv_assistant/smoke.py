"""Prueba cada modelo y cada clave por separado y muestra latencia, tokens o el error."""
import os

from .llm_router import PROVIDERS, AllProvidersFailed, LLMRouter

MESSAGES = [{"role": "user", "content": "Responde solo con la palabra: ok"}]


def _try(provider, model: str, key: str, label: str) -> None:
    # Se fuerza un único modelo y una única clave para no contar un respaldo como éxito del principal.
    os.environ[provider.model_env + "S"] = model
    os.environ[provider.key_env + "S"] = key
    try:
        result = LLMRouter(chains={"smoke": [provider.name]}).complete("smoke", MESSAGES, agent="smoke", max_tokens=300)
        print(f"{provider.name:9} OK     {label}  {result.latency_ms} ms  tokens={result.prompt_tokens}+{result.completion_tokens}")
    except AllProvidersFailed as exc:
        print(f"{provider.name:9} FALLO  {label}  {exc.attempts[-1]['error'] if exc.attempts else exc}")


def main() -> None:
    if not any(p.api_keys for p in PROVIDERS.values()):
        print("Ningún proveedor tiene clave. Copia .env.example a .env y rellena al menos una.")
        return
    for provider in PROVIDERS.values():
        keys = provider.api_keys
        models = list(dict.fromkeys([*provider.models, *provider.models_for('answer'), *provider.models_for('eval')]))  # los de cada rol, que son los que se usan de verdad
        if not keys:
            print(f"{provider.name:9} sin clave, se omite")
            continue
        saved = (os.environ.get(provider.model_env + "S"), os.environ.get(provider.key_env + "S"))
        for model in models:
            _try(provider, model, keys[0], f"modelo {model}")
        if len(keys) > 1:
            for index, key in enumerate(keys, start=1):
                _try(provider, models[0], key, f"clave {index}/{len(keys)} con {models[0]}")
        for var, value in zip((provider.model_env + "S", provider.key_env + "S"), saved, strict=True):
            if value is None:
                os.environ.pop(var, None)
            else:
                os.environ[var] = value


if __name__ == "__main__":
    main()
