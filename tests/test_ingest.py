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
