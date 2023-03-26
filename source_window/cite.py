from dataclasses import dataclass, replace

from .store import Hit, Store
from .text import lines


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


@dataclass(frozen=True)
class Check:
    status: str
    target: str
    matches: tuple[Citation, ...] = ()


def inspect(s: Store, c: Citation, target: str | None = None) -> Check:
    """Report literal line changes. No fuzzy match can approve a quote."""
    rev = s.resolve(target)
    if not verify(s, c):
        return Check("invalid", rev)
    try:
        doc = s.source(c.path, rev)
    except LookupError:
        return Check("removed", rev)
    if verify(s, replace(c, revision=rev)):
        return Check("unchanged", rev, (replace(c, revision=rev),))
    rows = lines(doc.text)
    needle = lines(c.quote)
    found = tuple(
        Citation(rev, c.path, n + 1, n + len(needle), c.quote)
        for n, value in enumerate(rows)
        if value == needle[0] and rows[n : n + len(needle)] == needle
    )
    state = "changed" if not found else "moved" if len(found) == 1 else "ambiguous"
    return Check(state, rev, found)


def follow_rename(s: Store, c: Citation, target: str | None = None) -> Check:
    result = inspect(s, c, target)
    if result.status != "removed":
        return result
    source_key = s.source(c.path, c.revision).key
    matches = tuple(
        replace(c, path=path, revision=result.target)
        for path, key in s.files(result.target).items()
        if key == source_key
    )
    if not matches:
        return result
    return Check("renamed" if len(matches) == 1 else "ambiguous", result.target, matches)
