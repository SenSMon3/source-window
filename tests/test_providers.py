import json

import httpx
import pytest
from source_window.http import ProviderError, base_url, call
from source_window.embeddings import Embeddings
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
        if r.url.path == "/v1/models":
            assert r.method == "GET"
            return httpx.Response(200, json={"data": [{"id": "example", "digest": next(ids)}]})
        assert r.url.path == "/v1/embeddings" and r.method == "POST"
        assert json.loads(r.content) == {"model": "example", "input": ["text"]}
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1, 0]}]})

    client = Embeddings("example", transport=httpx.MockTransport(serve))
    assert client.key.endswith("@one")
    assert client.encode(["text"]) == [[1, 0]]
    with pytest.raises(ProviderError):
        client.encode(["text"])


def test_model_missing():
    with pytest.raises(ProviderError):
        Embeddings("example", transport=reject(200, b"{}"))


def test_ambiguous_model_inventory():
    model = {"id": "example", "version": "v1"}
    payload = json.dumps({"data": [model, model]}).encode()
    with pytest.raises(ProviderError):
        Embeddings("example", transport=reject(200, payload))


def test_cache_requires_a_stable_version():
    transport = reject(200, b'{"data":[{"id":"example","created":123}]}')
    with pytest.raises(ProviderError):
        Embeddings("example", transport=transport)
    a = Embeddings("example", version="first", transport=transport)
    b = Embeddings("example", version="second", transport=transport)
    assert a.key != b.key
    c = Embeddings("example", "https://other.invalid/v1", version="first", transport=transport)
    assert a.key != c.key
    with pytest.raises(ProviderError):
        Embeddings("other", version="first", transport=transport)


def test_revision_changed_during_request():
    ids = iter(["a", "a", "b"])

    def serve(r):
        if r.url.path == "/v1/models":
            info = {"id": "example", "revision": next(ids)}
            return httpx.Response(200, json={"data": [info]})
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1]}]})

    client = Embeddings("example", transport=httpx.MockTransport(serve))
    with pytest.raises(ProviderError, match="changed"):
        client.encode(["text"])


def test_ordered_vectors_and_incomplete_batches():
    output = {}

    def serve(r):
        if r.url.path == "/v1/models":
            return httpx.Response(200, json={"data": [{"id": "example", "version": "v1"}]})
        return httpx.Response(200, json=output)

    client = Embeddings("example", transport=httpx.MockTransport(serve))
    first = {"index": 0, "embedding": [1, 0]}
    second = {"index": 1, "embedding": [0, 1]}
    output = {"model": "example", "data": [second, first]}
    assert client.encode(["one", "two"]) == [[1, 0], [0, 1]]
    for output in (
        {"data": [first]},
        {"data": [first, first]},
        {"data": [first, dict(second, index=True)]},
        {"data": [first, dict(second, index=2)]},
        {"data": [first, dict(second, truncated=True)]},
        {"data": [first, dict(second, embedding=[])]},
        {"model": "wrong", "data": [first, second]},
    ):
        with pytest.raises(ProviderError):
            client.encode(["one", "two"])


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
        assert "response_format" not in data
        system, user = data["messages"]
        assert system["role"] == "system"
        assert json.loads(system["content"].split("Allowed labels: ")[1]) == ["L1", "NONE"]
        assert json.loads(user["content"]) == {"question": "hello", "lines": {"L1": "hi"}}
        return httpx.Response(
            200, json={"choices": [{"message": {"content": '{"choice":"L1"}'}}]}
        )

    assert Selector(transport=httpx.MockTransport(serve)).choose("hello", {"L1": "hi"}) == "L1"
