import pytest

from source_window.store import Store, search
from source_window.text import Source
from source_window.vectors import cache, cosine, fuse, nearest, prepare, retrieve, unit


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


def test_nearest(db):
    f = Fake()
    with pytest.raises(RuntimeError):
        nearest(db, f, "fruit")
    prepare(db, f)
    assert [h.path for h, v in nearest(db, f, "fruit")] == ["a", "b"]
    assert [h.text for h, v in nearest(db, f, "other")] == ["train"]
    db.publish([Source("z", "lime")])
    with pytest.raises(RuntimeError):
        nearest(db, f, "fruit")
    with pytest.raises(ValueError):
        nearest(db, f, "fruit", min_cosine=1.5)
    with pytest.raises(ValueError):
        nearest(db, f, "")


def test_fusion(db):
    a, b = search(db, "apple")
    c = search(db, "train")[0]
    top = fuse([a, b], [(c, 1), (b, 0.9)])[0]
    assert (top.passage, top.lexical, top.dense) == (b, 2, 2)
    assert top.score == pytest.approx(2 / 22)
    db.publish([Source("d", "train")])
    with pytest.raises(ValueError):
        fuse([a], [(search(db, "train")[0], 0.1)])
    with pytest.raises(ValueError):
        fuse([], [], k=0)


def test_retrieve(db):
    f = Fake()
    assert not retrieve(db, "fruit")
    prepare(db, f)
    assert retrieve(db, "fruit", client=f)[0].passage.text == "apple"
    assert retrieve(db, "apple", client=f)[0].dense == 1


def test_weak_overlap(db):
    f = Fake()
    prepare(db, f)
    row = retrieve(db, "fruit market train", client=f)[0]
    assert row.passage.text == "apple" and row.lexical is None
    assert retrieve(db, "fruit market train")[0].passage.text == "train"
