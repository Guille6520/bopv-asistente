"""Chunking de las disposiciones del BOPV: un fragmento (chunk) por artículo, con ventanas para los muy largos."""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ARTICLE_RE = re.compile(r"^(Art[íi]culo\s+\d+[^\n]{0,120})$", re.MULTILINE)
MAX_CHARS = 1200
ANNEX_MARK = "ANEXOS (PDF oficial del BOPV)"  # lo que sigue es texto de los anexos en PDF (ver pdfs.py), no del cuerpo


@dataclass
class Chunk:
    chunk_id: str
    act_id: str
    title: str
    heading: str
    text: str
    metadata: dict = field(default_factory=dict)

    @property
    def index_text(self) -> str:
        """Texto que se indexa: título de la disposición, epígrafe y cuerpo."""
        return f"{self.title}\n{self.heading}\n{self.text}" if self.heading else f"{self.title}\n{self.text}"


def _windows(text: str, max_chars: int) -> list[str]:
    """Agrupa párrafos hasta max_chars; un párrafo más largo se corta por frases o, en último caso, a la fuerza."""
    pieces: list[str] = []
    for para in text.split("\n"):
        while len(para) > max_chars:
            cut = para.rfind(". ", 0, max_chars)
            cut = cut + 1 if cut > max_chars // 3 else max_chars
            pieces.append(para[:cut].strip())
            para = para[cut:].strip()
        if para:
            pieces.append(para)
    windows, current = [], ""
    for piece in pieces:
        if current and len(current) + len(piece) + 1 > max_chars:
            windows.append(current)
            current = piece
        else:
            current = f"{current}\n{piece}" if current else piece
    if current:
        windows.append(current)
    return windows


def chunk_act(record: dict, max_chars: int = MAX_CHARS) -> list[Chunk]:
    text, _, annex = (record.get("text") or "").partition(f"\n\n{ANNEX_MARK}\n")
    metadata = {k: record.get(k) for k in ("publish_date", "department", "normative_range", "section")}
    matches = list(ARTICLE_RE.finditer(text))
    sections: list[tuple[str, str]] = []
    if matches:
        sections.append(("Preámbulo", text[: matches[0].start()].strip()))
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            sections.append((m.group(1).strip(), text[m.end():end].strip()))
    else:
        sections.append(("", text.strip()))
    if annex.strip():
        sections.append(("Anexos (PDF oficial)", annex.strip()))

    chunks = [Chunk(f"{record['id']}#0", record["id"], record["title"], "Título", record["title"], metadata)]
    for heading, body in sections:
        for part in _windows(body, max_chars):
            chunks.append(Chunk(f"{record['id']}#{len(chunks)}", record["id"], record["title"], heading, part, metadata))
    return chunks


def load_acts(paths: list[Path]) -> dict[str, dict]:
    acts: dict[str, dict] = {}
    for path in paths:
        with Path(path).open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    record = json.loads(line)
                    acts[record["id"]] = record
    return acts


def chunk_acts(acts: dict[str, dict], max_chars: int = MAX_CHARS) -> list[Chunk]:
    return [c for record in acts.values() for c in chunk_act(record, max_chars)]
