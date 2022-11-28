import pytest
from source_window.text import Source, lines, split, terms


def test_offsets():
    doc = Source("notes.md", "A\r\n\r\n早安\rend")
    assert doc.excerpt(2, 3) == "\n早安"
    assert lines(doc.text) == ["A", "", "早安", "end"]
    assert Source("copy.md", doc.text).key == doc.key


@pytest.mark.parametrize("bounds", [(0, 1), (3, 2), (1, 9)])
def test_invalid_range(bounds):
    with pytest.raises(ValueError):
        Source("a", "a\nb\nc").excerpt(*bounds)


def test_nested_headings():
    doc = Source("guide.md", "# Guide\n\n## Tax\nLine one\nLine two\n\n## Billing\nLine three")
    blocks = split(doc.text)
    assert [(p.heading, p.start, p.end) for p in blocks] == [
        ("Guide / Tax", 4, 5),
        ("Guide / Billing", 8, 8),
    ]
    for p in blocks:
        assert doc.excerpt(p.start, p.end) == p.text


def test_budget_keeps_long_line_intact():
    assert [p.text for p in split("abcdef\n12\n34", 5)] == ["abcdef", "12\n34"]
    assert not split("# Title only")
    with pytest.raises(ValueError):
        split("text", 0)


def test_unicode():
    assert terms("Ｐａｙ_１２退款时间") == ["pay", "12", "退款", "款时", "时间"]
    assert terms("x OR * ' \"") == ["x", "or"]
