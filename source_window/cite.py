from dataclasses import dataclass

from .store import Hit, Store


@dataclass(frozen=True)
class Citation:
    revision: str
    path: str
    start: int
    end: int
    quote: str


def cite(s: Store, h: Hit, first: int | None = None, last: int | None = None) -> Citation:
    start = h.start if first is None else first
    end = h.end if last is None else last
    if not h.start <= start <= end <= h.end:
        raise ValueError("outside retrieved passage")
    doc = s.source(h.path, h.revision)
    if doc.excerpt(h.start, h.end) != h.text:
        raise ValueError("invalid passage")
    return Citation(h.revision, h.path, start, end, doc.excerpt(start, end))


def verify(s: Store, c: Citation) -> bool:
    try:
        return (
            bool(c.quote.strip())
            and s.source(c.path, c.revision).excerpt(c.start, c.end) == c.quote
        )
    except (ValueError, LookupError):
        return False
