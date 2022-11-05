import pytest
from source_window.text import Source, lines


def test_offsets():
    doc = Source("notes.md", "A\r\n\r\n早安\rend")
    assert doc.excerpt(2, 3) == "\n早安"
    assert lines(doc.text) == ["A", "", "早安", "end"]
    assert Source("copy.md", doc.text).key == doc.key


@pytest.mark.parametrize("bounds", [(0, 1), (3, 2), (1, 9)])
def test_invalid_range(bounds):
    with pytest.raises(ValueError):
        Source("a", "a\nb\nc").excerpt(*bounds)
