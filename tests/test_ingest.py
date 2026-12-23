from datetime import date

import httpx

from bopv_assistant import ingest

ACT = {"id": "2026/09/1", "name": " EBAZPENA, 2026ko uztailaren 13koa ", "publishDate": "2026-09-01T00:00:00Z", "text": {"content": "<p>Epea hilabetekoa da.</p>"}}


def client(seen):
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.params["lang"])
        return httpx.Response(200, json={"items": [ACT], "totalPages": 1})
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_fetch_month_asks_for_the_requested_language_and_marks_the_records():
    seen = []
    es = ingest.fetch_month(client(seen), 2026, 9)
    eu = ingest.fetch_month(client(seen), 2026, 9, "eu")
    assert seen == ["SPANISH", "BASQUE"]
    assert (es[0]["lang"], eu[0]["lang"]) == ("es", "eu") and eu[0]["id"] == "2026/09/1"


def test_a_null_text_does_not_abort_the_month():
    record = ingest.to_record({**ACT, "text": None}, "eu")
    assert record["text"] == "" and record["lang"] == "eu"


def test_a_stray_closing_script_does_not_swallow_the_rest():
    assert ingest.html_to_text("<p>antes</p></script><p>después</p>") == "antes\ndespués"
    assert ingest.html_to_text("<p>a</p><script>x()</script><p>b</p>") == "a\nb"


def test_an_empty_month_does_not_overwrite_what_was_there(tmp_path):
    path = ingest.save_month([{"id": "1"}], tmp_path, 2026, 9)
    assert ingest.save_month([], tmp_path, 2026, 9) is None
    assert path.read_text(encoding="utf-8") == '{"id": "1"}\n' and not list(tmp_path.glob("*.tmp"))


def test_last_months_crosses_the_year():
    assert ingest.last_months(3, date(2026, 1, 1)) == [(2026, 1), (2025, 12), (2025, 11)]


def test_last_months_survives_an_empty_and_a_failing_month(tmp_path, monkeypatch):
    def fetch(client, year, month, lang):
        if month == 2:
            raise httpx.ConnectError("caído")
        return [{"id": "x"}] if month == 1 else []
    monkeypatch.setattr(ingest, "last_months", lambda n: [(2026, 3), (2026, 2), (2026, 1)])
    monkeypatch.setattr(ingest, "fetch_month", fetch)
    monkeypatch.setattr("sys.argv", ["ingest", "--last-months", "3", "--out", str(tmp_path)])
    assert ingest.main() == 0
    assert [p.name for p in tmp_path.iterdir()] == ["2026-01.es.jsonl"]
