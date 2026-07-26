import pytest
from fastapi.testclient import TestClient

from source_window.api import create_app
from source_window.http import ProviderError
from source_window.store import Store
from source_window.text import Source


@pytest.fixture
def data(tmp_path):
    path = tmp_path / "db.sqlite"
    with Store(path) as s:
        rev = s.publish([Source("a", "A pending hold lasts seven days.")])
        s.publish([Source("a", "A pending hold lasts four days.")])
    return path, rev


def test_read(data):
    path, rev = data
    with TestClient(create_app(path)) as c:
        assert len(c.get("/v1/revisions").json()) == 2
        res = c.post("/v1/search", json={"query": "pending", "revision": rev})
        assert res.json()["hits"][0]["passage"]["text"].endswith("seven days.")
        assert (
            c.post("/v1/search", json={"query": "x", "revision": "missing"}).status_code == 404
        )
        assert c.post("/v1/search", json={"query": "x", "base": "other"}).status_code == 422
        assert c.post("/v1/index", json={}).status_code == 404


def test_answers(data):
    path, rev = data
    with TestClient(create_app(path)) as c:
        assert (
            c.post("/v1/answer", json={"query": "hold"})
            .json()["citation"]["quote"]
            .endswith("four days.")
        )
        assert c.post("/v1/answer", json={"query": "  "}).status_code == 422
        assert c.post("/v1/answer", json={"query": "moon"}).json()["status"] == "no_match"

    class Broken:
        def choose(self, *args):
            raise ProviderError("private response")

    with TestClient(create_app(path, selector=Broken())) as c:
        res = c.post("/v1/answer", json={"query": "hold", "revision": rev})
        assert res.status_code == 502 and "private" not in res.text


def test_check(data):
    path, rev = data
    with TestClient(create_app(path)) as c:
        quote = c.post("/v1/answer", json={"query": "pending", "revision": rev}).json()[
            "citation"
        ]
        assert c.post("/v1/check", json={"citation": quote}).json()["status"] == "changed"
        assert (
            c.post("/v1/check", json={"citation": quote, "target": rev}).json()["status"]
            == "unchanged"
        )
        quote["start"] = True
        assert c.post("/v1/check", json={"citation": quote}).status_code == 422


def test_settings(data, monkeypatch):
    from source_window.api import factory

    path, rev = data
    for name in ("SOURCE_WINDOW_EMBED_MODEL", "SOURCE_WINDOW_CHAT_URL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("SOURCE_WINDOW_DB", str(path))
    with TestClient(factory()) as c:
        assert c.get("/v1/revisions").status_code == 200
    monkeypatch.setenv("SOURCE_WINDOW_DB", str(path) + "x")
    with pytest.raises(RuntimeError):
        factory()


def test_readers_during_publish(data):
    import sqlite3

    path, old = data
    with Store(path) as writer, Store(path, readonly=True) as reader:
        writer.db.execute("BEGIN IMMEDIATE")
        writer._point(old)
        assert reader.resolve() != old
        with pytest.raises(sqlite3.OperationalError):
            reader.checkout(old)
        with TestClient(create_app(path)) as c:
            first = c.post("/v1/answer", json={"query": "hold"}).json()
            assert "four days" in first["citation"]["quote"]
            writer.db.commit()
            latest = c.post("/v1/answer", json={"query": "hold"}).json()
            assert latest["revision"] == old
            assert "seven days" in latest["citation"]["quote"]


def test_missing_vector_index(data):
    path, _ = data

    class Unready:
        key = "new"

        def encode(self, values):
            raise AssertionError("index check should happen first")

    with TestClient(create_app(path, encoder=Unready())) as client:
        assert client.post("/v1/search", json={"query": "hold"}).status_code == 503
