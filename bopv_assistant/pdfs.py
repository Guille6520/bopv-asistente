"""Anexos en PDF: descarga el PDF oficial de las disposiciones que remiten a él («Véase el .PDF») y añade al texto lo que el HTML no trae."""
import argparse
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx
from pypdf import PdfReader

from .chunking import ANNEX_MARK
from .ingest import API, get_page
from .retrieval import strip_accents

REF = "Véase el .PDF"
_NOISE = re.compile(  # cabecera y pie de cada página del boletín: «N.º 152», «miércoles 12 de agosto de 2026», «2026/3570 (3/12)»…
    r"^(BOLET[IÍ]N OFICIAL DEL PA[IÍ]S VASCO\b.*|\d{4}/\d+ \(\d+/\d+\)|N\.º \d+|"
    r"(lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo) \d{1,2} de \w+ de \d{4})$", re.I)
MAX_PDF_BYTES = 40_000_000  # un PDF mayor se descarta: se carga entero en memoria y pypdf lo interpreta
MAX_REDIRECTS = 5
MIN_DUP_KEY = 8  # una línea más corta que esto (una celda de tabla, «-», «92») se conserva aunque aparezca en el cuerpo


def _key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", strip_accents(text.lower()))


def pdf_text(path: Path) -> str:
    return "\n".join((page.extract_text() or "") for page in PdfReader(path).pages)


def annex_text(pdf: str, record: dict) -> str:
    """Líneas del PDF que el texto HTML de la disposición no contiene (los anexos), sin cabeceras ni pies de página.
    Una línea del PDF que ya está en el cuerpo (aunque cambie el salto de línea o el guion de partir palabras) se descarta."""
    known = _key(f"{record['title']} {record['text']}")
    kept = []
    for line in pdf.splitlines():
        line = line.strip()
        if not line or _NOISE.match(line) or line == record["id"].rsplit("/", 1)[-1]:  # el último caso: el número de la disposición, repetido en cada cabecera
            continue
        key = _key(line)
        if len(key) >= MIN_DUP_KEY and key in known:
            continue
        kept.append(line)
    return "\n".join(kept)


def _is_official_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.hostname or ""
    # el punto importa: sin él «evil-euskadi.eus» también terminaría en «euskadi.eus»
    return parsed.scheme == "https" and (host == "euskadi.eus" or host.endswith(".euskadi.eus"))


def _download(client: httpx.Client, url: str) -> bytes | None:
    """Descarga un PDF oficial. Cada redirección se comprueba ANTES de seguirla y la descarga se corta al pasar de
    MAX_PDF_BYTES. Devuelve None si algo no cuadra (otro dominio, otro tipo de contenido, demasiado grande)."""
    for _ in range(MAX_REDIRECTS + 1):
        if not _is_official_url(url):
            return None
        with client.stream("GET", url, follow_redirects=False, headers={"Accept": "application/pdf"}) as response:
            if response.is_redirect:
                url = urljoin(url, response.headers["location"])
                continue
            response.raise_for_status()
            if "pdf" not in response.headers.get("content-type", "").lower():
                return None
            body = bytearray()
            for piece in response.iter_bytes():
                body += piece
                if len(body) > MAX_PDF_BYTES:
                    return None
            return bytes(body)
    return None


def fetch_pdf(client: httpx.Client, act_id: str, pdf_dir: Path) -> tuple[Path, str] | None:
    """Descarga (o reutiliza) el PDF oficial de una disposición. Devuelve (ruta, url) o None si la API no lo ofrece."""
    dest = pdf_dir / (act_id.replace("/", "-") + ".pdf")
    data = get_page(client, f"{API}/{act_id}", {"lang": "SPANISH"})
    item = data["items"][0] if "items" in data else data
    url = next((d["url"] for d in item.get("downloadable", []) if d.get("format") == "pdf"), None)
    if url is None or not _is_official_url(url):
        return None
    if not dest.exists():
        content = _download(client, url)
        if content is None:
            return None
        pdf_dir.mkdir(parents=True, exist_ok=True)
        temp = dest.with_suffix(".tmp")  # escritura atómica: una interrupción no deja un PDF truncado en la caché
        temp.write_bytes(content)
        os.replace(temp, dest)
    return dest, url


def enrich_record(record: dict, client: httpx.Client, pdf_dir: Path) -> tuple[dict, str]:
    """Añade al texto los anexos del PDF. Devuelve (registro, estado): estado es «anexos», «sin remisión», «ya tenía»,
    «sin PDF», «sin anexos» o «error: …»; en todo caso salvo «anexos» el registro vuelve sin cambios."""
    if ANNEX_MARK in record["text"]:
        return record, "ya tenía"
    if REF not in record["text"]:
        return record, "sin remisión"
    try:
        fetched = fetch_pdf(client, record["id"], pdf_dir)
        if fetched is None:
            return record, "sin PDF"
        path, url = fetched
        annex = annex_text(pdf_text(path), record)
    except Exception as error:  # una disposición que falla no debe parar la ingesta de las demás
        return record, f"error: {type(error).__name__}"
    if not annex:
        return record, "sin anexos"
    return dict(record, text=f"{record['text']}\n\n{ANNEX_MARK}\n{annex}", pdf_url=url, annex_chars=len(annex)), "anexos"


def main() -> None:
    parser = argparse.ArgumentParser(description="Añade los anexos en PDF del BOPV a los JSONL de disposiciones")
    parser.add_argument("--glob", default="data/raw_big/*.es.jsonl", help="JSONL de entrada")
    parser.add_argument("--out-dir", type=Path, default=Path("data/raw_pdf"), help="carpeta de los JSONL enriquecidos")
    parser.add_argument("--pdf-dir", type=Path, default=Path("data/pdf"), help="caché de los PDF descargados")
    parser.add_argument("--limit", type=int, help="procesa solo las N primeras disposiciones con remisión (para probar)")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    done = 0
    with httpx.Client(timeout=60, headers={"Accept": "application/json"}) as client:
        for source in sorted(Path(".").glob(args.glob)):
            out_lines = []
            for line in source.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                record = json.loads(line)
                if REF in record["text"] and ANNEX_MARK not in record["text"] and (not args.limit or done < args.limit):
                    done += 1
                    record, status = enrich_record(record, client, args.pdf_dir)
                    time.sleep(0.2)  # el portal es público: sin prisas
                else:
                    status = "ya tenía" if ANNEX_MARK in record["text"] else "sin remisión" if REF not in record["text"] else "pendiente"
                counts[status] = counts.get(status, 0) + 1
                out_lines.append(json.dumps(record, ensure_ascii=False))
            (args.out_dir / source.name).write_text("\n".join(out_lines) + "\n", encoding="utf-8")
            print(f"{source.name}: {len(out_lines)} disposiciones", flush=True)
    print("Resultado:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()
