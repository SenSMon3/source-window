import pytest
from source_window.store import Store
from source_window.text import Source
from source_window.vectors import cache, cosine, prepare, unit


@pytest.mark.parametrize(
    "bad", [[], [0, 0], [1, float("inf")], [float("nan")], [True], [1e308]]
)
def test_vector_rejected(bad):
    with pytest.raises(ValueError):
        unit(bad)


def test_cosine():
    assert cosine(unit([3, 4]), unit([0, 5])) == pytest.approx(0.8)
    with pytest.raises(ValueError):
        cosine(unit([1]), unit([1, 2]))


class Fake:
    key = "test"

    def encode(self, texts):
        return [[1, 0] if "apple" in text or "fruit" in text else [0, 1] for text in texts]


@pytest.fixture
def db():
    with Store(":memory:") as s:
        s.publish([Source("a", "apple\n\ntrain"), Source("b", "apple")])
        yield s


def test_cache(db):
    f = Fake()
    out = prepare(db, f, batch=1)
    assert (out.computed, out.unique, out.passages) == (2, 2, 3)
    assert prepare(db, f).computed == 0
    db.publish([Source("c", "apple\n\ncheese")])
    assert prepare(db, f).computed == 1
    f.key = "v2"
    assert prepare(db, f).computed == 2


@pytest.mark.parametrize("result", [[[1]], [[1, 0], [1]], [[1], [0]]])
def test_bad_batch(db, result):
    f = Fake()
    f.encode = lambda texts: result
    with pytest.raises(ValueError):
        prepare(db, f)
    assert cache(db, f.key) == {}
