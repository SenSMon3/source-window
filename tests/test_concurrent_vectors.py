import pytest
from fastapi.testclient import TestClient

from source_window.api import create_app
from source_window.store import Store
from source_window.text import Source
from source_window.vectors import cache, prepare


class Encoder:
    key = "local"

    def encode(self, values):
        return [[1, 0] for _ in values]


def test_concurrent_model_width_change_is_atomic(tmp_path):
    path = tmp_path / "db"
    with Store(path) as slow, Store(path) as fast:
        rev = slow.publish([Source("a", "one")])
        newer = fast.publish([Source("b", "two")])

        class Slow(Encoder):
            def encode(self, inputs):
                prepare(fast, Encoder(), newer)
                return [[1, 0, 1] for _ in inputs]

        with pytest.raises(ValueError, match="during preparation"):
            prepare(slow, Slow(), rev)
        assert list(cache(fast, "local").values()) == [(1, 0)]
        assert prepare(slow, Encoder(), rev).computed == 1
        assert len(cache(fast, "local")) == 2


@pytest.mark.parametrize("bad", [[0, 0], [1], [True, 0], [10**400, 0], ["x", 1], {}, None])
def test_malformed_query_vector_is_a_provider_error(tmp_path, bad):
    path = tmp_path / "db"
    with Store(path) as s:
        s.publish([Source("a", "one")])
        prepare(s, Encoder())

    class Broken(Encoder):
        def encode(self, values):
            return [bad]

    with TestClient(create_app(path, encoder=Broken())) as c:
        for endpoint in ("search", "answer"):
            assert c.post("/v1/" + endpoint, json={"query": "one"}).status_code == 502
