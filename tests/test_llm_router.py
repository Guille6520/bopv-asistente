import json

import httpx
import pytest

from bopv_assistant.llm_router import AllProvidersFailed, LLMRouter, Provider

PROVIDERS = {
    "a": Provider("a", "https://a.test/v1", "TEST_KEY_A", "TEST_MODEL_A", "model-a"),
    "b": Provider("b", "https://b.test/v1", "TEST_KEY_B", "TEST_MODEL_B", "model-b"),
}
CHAINS = {"answer": ["a", "b"]}
MESSAGES = [{"role": "user", "content": "hola"}]


def ok(text="respuesta"):
    return httpx.Response(200, json={"model": "m", "choices": [{"message": {"content": text}}],
                                     "usage": {"prompt_tokens": 7, "completion_tokens": 3}})


def make_router(handler, tmp_path):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return LLMRouter(chains=CHAINS, providers=PROVIDERS, client=client, trace_dir=tmp_path)


def read_trace(tmp_path):
    return [json.loads(line) for f in tmp_path.glob("*.jsonl") for line in f.read_text(encoding="utf-8").splitlines()]


@pytest.fixture(autouse=True)
def keys(monkeypatch):
    monkeypatch.setenv("TEST_KEY_A", "ka")
    monkeypatch.setenv("TEST_KEY_B", "kb")


def test_primary_provider_answers(tmp_path):
    router = make_router(lambda request: ok(), tmp_path)
    result = router.complete("answer", MESSAGES, agent="test")
    assert (result.provider, result.text, result.prompt_tokens) == ("a", "respuesta", 7)
    assert [e["status"] for e in read_trace(tmp_path)] == ["ok"]


def test_falls_back_on_rate_limit(tmp_path):
    def handler(request):
        return httpx.Response(429) if request.url.host == "a.test" else ok("desde b")

    result = make_router(handler, tmp_path).complete("answer", MESSAGES, agent="test")
    assert result.provider == "b"
    assert result.attempts == [{"provider": "a", "model": "model-a", "error": "HTTP 429"}]
    assert [e["status"] for e in read_trace(tmp_path)] == ["error", "fallback"]


def test_falls_back_on_network_error_and_empty_reply(tmp_path):
    def handler(request):
        if request.url.host == "a.test":
            raise httpx.ConnectTimeout("lento")
        return ok("ok")

    assert make_router(handler, tmp_path).complete("answer", MESSAGES, agent="test").provider == "b"
    assert make_router(lambda r: ok("   ") if r.url.host == "a.test" else ok(), tmp_path).complete(
        "answer", MESSAGES, agent="test").provider == "b"


def test_skips_provider_without_key(monkeypatch, tmp_path):
    monkeypatch.delenv("TEST_KEY_A")
    seen = []
    router = make_router(lambda r: (seen.append(r.url.host), ok())[1], tmp_path)
    assert router.complete("answer", MESSAGES, agent="test").provider == "b"
    assert seen == ["b.test"]


def test_cooldown_avoids_hammering_a_failed_provider(tmp_path):
    seen = []

    def handler(request):
        seen.append(request.url.host)
        return httpx.Response(429) if request.url.host == "a.test" else ok()

    router = make_router(handler, tmp_path)
    router.complete("answer", MESSAGES, agent="test")
    router.complete("answer", MESSAGES, agent="test")
    assert seen == ["a.test", "b.test", "b.test"]


def test_tries_next_model_of_same_provider_first(monkeypatch, tmp_path):
    monkeypatch.setenv("TEST_MODEL_AS", "m1, m2")
    seen = []

    def handler(request):
        model = json.loads(request.content)["model"]
        seen.append((request.url.host, model))
        return httpx.Response(429) if model == "m1" else ok()

    router = make_router(handler, tmp_path)
    assert router.complete("answer", MESSAGES, agent="test").provider == "a"
    assert seen == [("a.test", "m1"), ("a.test", "m2")]
    # m1 queda en enfriamiento pero m2 sigue disponible sin pasar al proveedor b
    router.complete("answer", MESSAGES, agent="test")
    assert seen[2:] == [("a.test", "m2")]


def test_rotates_keys_on_rate_limit(monkeypatch, tmp_path):
    monkeypatch.setenv("TEST_KEY_AS", "k1,k2")
    seen = []

    def handler(request):
        key = request.headers["authorization"].removeprefix("Bearer ")
        seen.append((request.url.host, key))
        return httpx.Response(429) if key == "k1" else ok()

    router = make_router(handler, tmp_path)
    assert router.complete("answer", MESSAGES, agent="test").provider == "a"
    assert seen == [("a.test", "k1"), ("a.test", "k2")]


def test_retired_model_skips_all_keys_and_is_remembered(monkeypatch, tmp_path):
    monkeypatch.setenv("TEST_KEY_AS", "k1,k2")
    monkeypatch.setenv("TEST_MODEL_AS", "old,new")
    seen = []

    def handler(request):
        model = json.loads(request.content)["model"]
        seen.append(model)
        return httpx.Response(410) if model == "old" else ok()

    router = make_router(handler, tmp_path)
    router.complete("answer", MESSAGES, agent="test")
    router.complete("answer", MESSAGES, agent="test")
    assert seen == ["old", "new", "new"]


def test_role_specific_model_order(monkeypatch, tmp_path):
    monkeypatch.setenv("TEST_MODEL_AS", "general")
    monkeypatch.setenv("TEST_MODEL_AS_JUDGE", "juez")
    seen = []

    def handler(request):
        seen.append(json.loads(request.content)["model"])
        return ok()

    client = httpx.Client(transport=httpx.MockTransport(handler))
    router = LLMRouter(chains={"answer": ["a"], "judge": ["a"]}, providers=PROVIDERS, client=client, trace_dir=tmp_path)
    router.complete("answer", MESSAGES, agent="test")
    router.complete("judge", MESSAGES, agent="test")
    assert seen == ["general", "juez"]


def test_raises_when_everything_fails(tmp_path):
    router = make_router(lambda request: httpx.Response(503), tmp_path)
    with pytest.raises(AllProvidersFailed) as error:
        router.complete("answer", MESSAGES, agent="test")
    assert len(error.value.attempts) == 2


def test_waits_for_the_soonest_cooldown_instead_of_failing(monkeypatch, tmp_path):
    import bopv_assistant.llm_router as module
    slept = []
    router = make_router(lambda request: ok(), tmp_path)
    # Todo enfriándose durante 2 s (límites de velocidad): debe esperar y luego responder, no fallar al instante.
    for name, provider in PROVIDERS.items():
        router._cooldown_until[(name, provider.models[0], None)] = module.time.monotonic() + 2
    # Con el sleep simulado el tiempo no avanza: el enfriamiento se levanta al esperar.
    monkeypatch.setattr(module.time, "sleep", lambda seconds: (slept.append(seconds), router._cooldown_until.clear()))
    assert router.complete("answer", MESSAGES, agent="test").text == "respuesta"
    assert len(slept) == 1 and 0 < slept[0] <= 3


def test_error_message_says_cooling_instead_of_no_key(tmp_path):
    import bopv_assistant.llm_router as module
    router = make_router(lambda request: ok(), tmp_path)
    for name, provider in PROVIDERS.items():
        router._cooldown_until[(name, provider.models[0], None)] = module.time.monotonic() + 999
    with pytest.raises(AllProvidersFailed, match="enfriamiento"):
        router.complete("answer", MESSAGES, agent="test")


def test_per_model_params_are_sent_only_to_that_model(monkeypatch, tmp_path):
    monkeypatch.setenv("TEST_MODEL_AS", "think,plain")
    monkeypatch.setenv("TEST_MODEL_A_PARAMS", json.dumps({"think": {"chat_template_kwargs": {"enable_thinking": False}}}))
    bodies = {}

    def handler(request):
        body = json.loads(request.content)
        bodies[body["model"]] = body
        return httpx.Response(429) if body["model"] == "think" else ok()

    make_router(handler, tmp_path).complete("answer", MESSAGES, agent="test")
    assert bodies["think"]["chat_template_kwargs"] == {"enable_thinking": False}
    assert "chat_template_kwargs" not in bodies["plain"]


def test_bad_params_json_is_ignored(monkeypatch, tmp_path):
    monkeypatch.setenv("TEST_MODEL_A_PARAMS", "{no es json")
    assert make_router(lambda request: ok(), tmp_path).complete("answer", MESSAGES, agent="test").provider == "a"


def test_per_call_extra_params_override_model_params(monkeypatch, tmp_path):
    monkeypatch.setenv("TEST_MODEL_A_PARAMS", json.dumps({"model-a": {"chat_template_kwargs": {"enable_thinking": False}}}))
    seen = []

    def handler(request):
        seen.append(json.loads(request.content).get("chat_template_kwargs"))
        return ok()

    router = make_router(handler, tmp_path)
    router.complete("answer", MESSAGES, agent="test")
    router.complete("answer", MESSAGES, agent="test", extra={"chat_template_kwargs": {"enable_thinking": True}})
    assert seen == [{"enable_thinking": False}, {"enable_thinking": True}]


def test_non_json_reply_counts_as_a_model_failure(tmp_path):
    def handler(request):
        return httpx.Response(200, text="<html>error</html>") if request.url.host == "a.test" else ok()

    result = make_router(handler, tmp_path).complete("answer", MESSAGES, agent="test")
    assert result.provider == "b"


def test_a_rejected_request_does_not_cool_down_the_model(tmp_path):
    calls = []

    def handler(request):
        calls.append(request.url.host)
        return httpx.Response(400) if len(calls) == 1 else ok("segunda")

    router = make_router(handler, tmp_path)
    router.complete("answer", MESSAGES, agent="test")                  # a rechaza (400) y responde b
    assert router.complete("answer", MESSAGES, agent="test").provider == "a"   # a sigue disponible: un 400 es de esa llamada


def test_a_timeout_cools_down_only_briefly(tmp_path):
    from bopv_assistant.llm_router import TRANSIENT_COOLDOWN_SECONDS

    def handler(request):
        if request.url.host == "a.test":
            raise httpx.ReadTimeout("lento")
        return ok()

    router = make_router(handler, tmp_path)
    router.complete("answer", MESSAGES, agent="test")
    assert 0 < router._cooling("a", "model-a", 0) <= TRANSIENT_COOLDOWN_SECONDS


def test_unexpected_content_shape_is_a_model_failure_not_a_crash(tmp_path):
    def handler(request):
        if request.url.host == "a.test":
            return httpx.Response(200, json={"choices": [{"message": {"content": [{"type": "text", "text": "x"}]}}], "usage": "n/a"})
        return ok("desde b")

    assert make_router(handler, tmp_path).complete("answer", MESSAGES, agent="test").provider == "b"
