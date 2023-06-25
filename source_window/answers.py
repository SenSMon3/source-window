from .cite import Citation, cite
from .store import Store
from .text import lines, terms
from .vectors import Rank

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
