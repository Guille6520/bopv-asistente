"""Ejemplo: responde una pregunta sobre los datos de data/raw. Uso: python -m bopv_assistant.ask "pregunta" """
import argparse
import sys

from .answer import answer
from .llm_router import AllProvidersFailed


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", default="¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi para centros educativos?")
    args = parser.parse_args()
    try:
        result = answer(args.question)
    except AllProvidersFailed as exc:
        sys.exit(f"{exc}. Rellena alguna clave en .env (ver .env.example).")
    print(f"Pregunta: {args.question}\n\n{result.text}\n")
    for c in result.citations:
        print(f"  [{c.act_id}] «{c.quote}»")
    print(f"\nabstained={result.abstained}  run_id={result.run_id} (traza en data/traces)")


if __name__ == "__main__":
    main()
