"""Descarga las disposiciones del BOPV y las guarda como JSONL en castellano."""
import argparse
import json
import time
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx

API = "https://api.euskadi.eus/bopv/administrative-acts"
LANG = "es"  # idioma por defecto: castellano
API_LANGS = {"es": "SPANISH", "eu": "BASQUE"}  # código del proyecto -> valor de lang en la API (el vasco no está documentado oficialmente: es comportamiento observado)
PAGE_SIZE = 50
MADRID = ZoneInfo("Europe/Madrid")
BLOCK_TAGS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}
SKIP_TAGS = {"script", "style"}


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self._skip += 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self._skip -= 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html or "")
    lines = (" ".join(line.split()) for line in "".join(parser.parts).split("\n"))
    return "\n".join(line for line in lines if line)


def local_date(iso_utc: str | None) -> str | None:
    # La API devuelve la medianoche local en UTC (p. ej. 2026-08-31T22:00:00Z es el 1 de septiembre).
    if not iso_utc:
        return None
    moment = datetime.fromisoformat(iso_utc.replace("Z", "+00:00"))
    return moment.astimezone(MADRID).date().isoformat()


def to_record(act: dict, lang: str = LANG) -> dict:
    return {
        "id": act["id"],
        "lang": lang,
        "title": act["name"].strip(),
        "publish_date": local_date(act.get("publishDate")),
        "disposal_date": local_date(act.get("disposalDate")),
        "department": act.get("department"),
        "issuing_body": act.get("issuingBody"),
        "normative_range": act.get("normativeRange"),
        "state": act.get("state"),
        "territorial_scope": act.get("territorialScope"),
        "section": act.get("section"),
        "themes": [
            {"name": theme["name"], "subjects": [s["name"] for s in theme.get("subjects", [])]}
            for theme in act.get("themes", [])
        ],
        "text": html_to_text((act.get("text") or {}).get("content") or ""),
    }


def get_page(client: httpx.Client, url: str, params: dict, retries: int = 3) -> dict:
    for attempt in range(1, retries + 1):
        try:
            response = client.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError:
            if attempt == retries:
                raise
            time.sleep(2 * attempt)


def fetch_month(client: httpx.Client, year: int, month: int, lang: str = LANG) -> list[dict]:
    records, page = [], 1
    while True:
        params = {"itemsOfPage": PAGE_SIZE, "currentPage": page, "lang": API_LANGS[lang]}
        data = get_page(client, f"{API}/{year}/{month}", params)
        records += [to_record(act, lang) for act in data["items"]]
        if page >= data["totalPages"]:
            return records
        page += 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--month", type=int, required=True)
    parser.add_argument("--out", type=Path, default=Path("data/raw"))
    parser.add_argument("--lang", choices=sorted(API_LANGS), default=LANG, help="es: castellano; eu: euskera (mismos id en las dos versiones)")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=60, follow_redirects=True) as client:
        records = fetch_month(client, args.year, args.month, args.lang)
        path = args.out / f"{args.year}-{args.month:02d}.{args.lang}.jsonl"
        with path.open("w", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"{path}: {len(records)} disposiciones")


if __name__ == "__main__":
    main()
