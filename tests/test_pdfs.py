import httpx

from bopv_assistant import pdfs
from bopv_assistant.chunking import ANNEX_MARK, chunk_act

RECORD = {"id": "2026/08/3570", "title": "ORDEN de 29 de julio de 2026, por la que se resuelve el concurso",
          "text": "Artículo 1\nSe adjudican los puestos del anexo I. (Véase el .PDF)\nArtículo 2\nLa presente Orden entra en vigor mañana."}
PDF = "\n".join([
    "BOLETÍN OFICIAL DEL PAÍS VASCO", "N.º 152", "miércoles 12 de agosto de 2026", "3570",
    "Se adjudican los puestos del anexo I.",              # ya está en el cuerpo: se descarta
    "ANEXO I", "Apellido Ejemplo, Nombre ***0000** 49 92", "-", "2026/3570 (3/12)",
])


def test_annex_text_keeps_only_what_the_html_lacks():
    annex = pdfs.annex_text(PDF, RECORD)
    assert annex.splitlines() == ["ANEXO I", "Apellido Ejemplo, Nombre ***0000** 49 92", "-"]  # sin cabeceras, sin lo duplicado, con las celdas cortas


def test_chunking_gives_the_annex_its_own_heading():
    record = dict(RECORD, text=f"{RECORD['text']}\n\n{ANNEX_MARK}\nApellido Ejemplo, Nombre ***0000** 49 92")
    chunks = chunk_act(record)
    annex = [c for c in chunks if c.heading == "Anexos (PDF oficial)"]
    assert len(annex) == 1 and "Apellido Ejemplo" in annex[0].text
    assert not any("Apellido Ejemplo" in c.text for c in chunks if c.heading != "Anexos (PDF oficial)")  # no se cuela en el último artículo


def _client(pdf_status=200, content_type="application/pdf"):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "api.euskadi.eus":
            return httpx.Response(200, json={"items": [{"downloadable": [{"format": "epub", "url": "https://x/e.epub"},
                                                                          {"format": "pdf", "url": "https://www.euskadi.eus/a.pdf"}]}]})
        return httpx.Response(pdf_status, content=b"%PDF-fake", headers={"content-type": content_type})
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_enrich_record_appends_the_annex(tmp_path, monkeypatch):
    monkeypatch.setattr(pdfs, "pdf_text", lambda path: PDF)
    record, status = pdfs.enrich_record(RECORD, _client(), tmp_path)
    assert status == "anexos"
    assert ANNEX_MARK in record["text"] and "Apellido Ejemplo" in record["text"] and record["pdf_url"].endswith("a.pdf")
    assert (tmp_path / "2026-08-3570.pdf").exists()
    again, status = pdfs.enrich_record(record, _client(), tmp_path)
    assert status == "ya tenía" and again == record


def test_enrich_record_leaves_the_record_alone_when_there_is_nothing_to_add(tmp_path, monkeypatch):
    plain = dict(RECORD, text="Texto sin remisiones.")
    assert pdfs.enrich_record(plain, _client(), tmp_path) == (plain, "sin remisión")
    monkeypatch.setattr(pdfs, "pdf_text", lambda path: "Se adjudican los puestos del anexo I.")
    assert pdfs.enrich_record(RECORD, _client(), tmp_path) == (RECORD, "sin anexos")
    assert pdfs.enrich_record(RECORD, _client(content_type="text/html"), tmp_path / "otro")[1] == "sin PDF"


def test_enrich_record_survives_a_broken_pdf(tmp_path, monkeypatch):
    def boom(path):
        raise ValueError("pdf corrupto")
    monkeypatch.setattr(pdfs, "pdf_text", boom)
    assert pdfs.enrich_record(RECORD, _client(), tmp_path) == (RECORD, "error: ValueError")


def test_only_euskadi_and_its_subdomains_are_official():
    assert pdfs._is_official_url("https://www.euskadi.eus/a.pdf") and pdfs._is_official_url("https://euskadi.eus/a.pdf")
    for evil in ("https://evil-euskadi.eus/a.pdf", "https://euskadi.eus.evil.com/a.pdf", "http://www.euskadi.eus/a.pdf",
                 "https://www.euskadi.eus@evil.com/a.pdf", "file:///etc/passwd"):
        assert not pdfs._is_official_url(evil), evil


def test_a_redirect_outside_euskadi_is_never_requested():
    asked = []

    def handler(request):
        asked.append(request.url.host)
        return httpx.Response(302, headers={"location": "http://169.254.169.254/latest"})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert pdfs._download(client, "https://www.euskadi.eus/a.pdf") is None
    assert asked == ["www.euskadi.eus"]


def test_an_internal_redirect_is_followed_and_a_huge_pdf_is_cut(monkeypatch):
    def handler(request):
        if request.url.path == "/a.pdf":
            return httpx.Response(302, headers={"location": "/b.pdf"})
        return httpx.Response(200, content=b"x" * 100, headers={"content-type": "application/pdf"})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert pdfs._download(client, "https://www.euskadi.eus/a.pdf") == b"x" * 100
        monkeypatch.setattr(pdfs, "MAX_PDF_BYTES", 50)
        assert pdfs._download(client, "https://www.euskadi.eus/a.pdf") is None
