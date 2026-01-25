import json

import httpx
import pytest

from source_window.http import ProviderError, base_url, call
from source_window.ollama import Ollama
from source_window.provider import Selector


def reject(status, content):
    return httpx.MockTransport(lambda r: httpx.Response(status, content=content))


@pytest.mark.parametrize(
    "url", ["file:///tmp/x", "https://key@host", "https://host?x=1", "http:foo", "/path"]
)
def test_bad_base(url):
    with pytest.raises(ValueError):
        base_url(url)


@pytest.mark.parametrize(
    "status,content",
    [(302, b"{}"), (429, b"quota"), (200, b"no"), (200, b"[]"), (200, b"{" + b" " * 10 + b"}")],
)
def test_no_unexpected_bodies(status, content):
    with pytest.raises(ProviderError):
        call("https://test.invalid", transport=reject(status, content), max_bytes=5)


def test_identity():
    ids = iter(["one", "one", "one", "two"])

    def serve(r):
        if r.url.path == "/api/tags":
            return httpx.Response(
                200, json={"models": [{"name": "bge-m3:latest", "digest": next(ids)}]}
            )
        assert json.loads(r.content)["truncate"] is False
        return httpx.Response(200, json={"embeddings": [[1, 0]]})

    client = Ollama(transport=httpx.MockTransport(serve))
    assert client.key.endswith("@one")
    assert client.encode(["text"]) == [[1, 0]]
    with pytest.raises(ProviderError):
        client.encode(["text"])


def test_model_missing():
    with pytest.raises(ProviderError):
        Ollama(transport=reject(200, b"{}"))


@pytest.mark.parametrize(
    "payload",
    [
        b'{"choices": [],"choices": []}',
        b'{"ok":true,"error":null}',
        b'{"value":NaN}',
        b'{"value":"\xff"}',
    ],
)
def test_reject_ambiguous_provider_envelopes(payload):
    with pytest.raises(ProviderError):
        call("http://test.invalid", transport=reject(200, payload))


@pytest.mark.parametrize(
    "variant", ["error", "numeric-object", "refusal", "truncated", "duplicate", "role"]
)
def test_invalid_provider_cannot_select_line(variant, monkeypatch):
    monkeypatch.delenv("SOURCE_WINDOW_TOKEN", raising=False)
    msg = {"content": json.dumps({"choice": "L1"})}
    choice = {"message": msg}
    payload = {"choices": [choice]}
    if variant == "error":
        payload["error"] = {"message": "upstream failed"}
    if variant == "numeric-object":
        payload["choices"] = {"0": choice}
    if variant == "refusal":
        msg["refusal"] = "blocked"
    if variant == "truncated":
        choice["finish_reason"] = "length"
    if variant == "duplicate":
        payload["choices"].append(choice)
    if variant == "role":
        msg["role"] = "user"
    with pytest.raises(ProviderError):
        Selector(transport=reject(200, json.dumps(payload).encode())).choose(
            "hello", {"L1": "hi"}
        )


@pytest.mark.parametrize(
    "value",
    [
        '{"choice":"L1","quote":"lie"}',
        '{"choice":"L1","choice":"L2"}',
        "[]",
        "bad",
        '{"choice":1}',
    ],
)
def test_strict_selection(value, monkeypatch):
    monkeypatch.delenv("SOURCE_WINDOW_TOKEN", raising=False)
    payload = json.dumps({"choices": [{"message": {"content": value}}]}).encode()
    with pytest.raises(ProviderError):
        Selector(transport=reject(200, payload)).choose("hello", {"L1": "hi"})


def test_selection(monkeypatch):
    monkeypatch.delenv("SOURCE_WINDOW_TOKEN", raising=False)

    def serve(req):
        assert req.url.path == "/v1/chat/completions" and not req.headers.get("authorization")
        data = json.loads(req.content)
        schema = data["response_format"]["json_schema"]["schema"]
        assert schema["properties"]["choice"]["enum"] == ["L1", "NONE"]
        return httpx.Response(
            200, json={"choices": [{"message": {"content": '{"choice":"L1"}'}}]}
        )

    assert Selector(transport=httpx.MockTransport(serve)).choose("hello", {"L1": "hi"}) == "L1"
