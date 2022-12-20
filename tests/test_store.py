import pytest
from source_window.store import manifest, revision_id
from source_window.text import Source


def test_manifest():
    x, y = Source("a", "first"), Source("b", "first")
    assert revision_id(manifest([x, y])) == revision_id(manifest([y, x]))
    assert revision_id(manifest([x])) != revision_id(manifest([y]))


@pytest.mark.parametrize("name", ["", ".", "..", "/aa", "x//y", "../x", "p\\q"])
def test_path(name):
    with pytest.raises(ValueError):
        manifest([Source(name, "text")])


def test_duplicate():
    with pytest.raises(ValueError):
        manifest([Source("a", "x"), Source("a", "y")])
    with pytest.raises(ValueError):
        manifest([])
