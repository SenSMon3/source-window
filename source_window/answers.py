from dataclasses import dataclass
from typing import Protocol

from .cite import Citation, cite
from .store import Store
from .text import lines, terms
from .vectors import Encoder, Rank, retrieve

_SKIP = set(
    "how when who which where can could what is are will my i of to and if a an it do in by on the for or with about this from me we has have does be".split()
)


def anchors(query: str) -> set[str]:
    return set(terms(query)) - _SKIP


def choices(s: Store, rows: list[Rank], q: str, max_lines: int = 12) -> dict[str, Citation]:
    candidates = {}
    wanted = anchors(q)
    for r in rows:
        p = r.passage
        for n, line in enumerate(lines(p.text), p.start):
            if not line.strip() or len(line) > 480:
                continue
            overlap = len(anchors(line) & wanted)
            if not overlap and not (anchors(p.heading) & wanted or r.dense):
                continue
            c = cite(s, p, n, n)
            candidates[c] = (overlap, r.score)
    ordered = sorted(
        candidates, key=lambda c: (-candidates[c][0], -candidates[c][1], c.path, c.start)
    )
    return {f"L{i}": c for i, c in enumerate(ordered[:max_lines], 1)}


class Picker(Protocol):
    def choose(self, question: str, options: dict[str, str]) -> str: ...


@dataclass(frozen=True)
class Answer:
    revision: str
    status: str
    mode: str
    citation: Citation | None


def answer(
    s: Store,
    q: str,
    *,
    rev: str | None = None,
    client: Encoder | None = None,
    selector: Picker | None = None,
) -> Answer:
    rev = s.resolve(rev)
    mode = "selector" if selector else "overlap"
    if not q.strip() or len(q) > 2048:
        raise ValueError("expected a short question")
    if not anchors(q):
        return Answer(rev, "no_match", mode, None)
    rows = retrieve(s, q, rev=rev, client=client)
    options = choices(s, rows, q)
    if not options:
        return Answer(rev, "no_match", mode, None)
    if selector:
        selected = selector.choose(q, {k: v.quote for k, v in options.items()})
        if selected == "NONE":
            return Answer(rev, "abstained", mode, None)
        if not isinstance(selected, str) or selected not in options:
            return Answer(rev, "invalid_choice", mode, None)
    else:
        selected = "L1"
        if not anchors(q) & anchors(options[selected].quote):
            return Answer(rev, "no_match", mode, None)
    return Answer(rev, "quoted", mode, options[selected])
