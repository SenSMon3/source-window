import json
from dataclasses import dataclass
from math import isfinite, sqrt
from typing import Protocol

from .http import ProviderError
from .store import Hit, Store, hit, search, table_name
from .text import digest

Vector = tuple[float, ...]


def unit(values: list[float]) -> Vector:
    try:
        if (
            not isinstance(values, list)
            or not values
            or any(type(v) not in (float, int) or not isfinite(v) for v in values)
        ):
            raise ValueError("invalid embedding")
        norm = sqrt(sum(x * x for x in values))
    except OverflowError as exc:
        raise ValueError("embedding out of range") from exc
    if not norm or not isfinite(norm):
        raise ValueError("invalid embedding norm")
    return tuple(v / norm for v in values)


def cosine(a: Vector, b: Vector) -> float:
    if len(a) != len(b):
        raise ValueError("embedding width changed")
    return sum(x * y for x, y in zip(a, b, strict=True))


class Encoder(Protocol):
    key: str

    def encode(self, texts: list[str]) -> list[list[float]]: ...


@dataclass(frozen=True)
class Prepared:
    revision: str
    model: str
    passages: int
    unique: int
    computed: int


def passages(s: Store, rev: str) -> list[Hit]:
    return [
        hit(rev, r)
        for r in s.db.execute(f"SELECT * FROM {table_name(rev)} ORDER BY path,start")
    ]


def input_text(p: Hit) -> str:
    return f"{p.heading}\n{p.text}".strip()


def cache(s: Store, model: str) -> dict[str, Vector]:
    exists = s.db.execute(
        "SELECT 1 FROM sqlite_schema WHERE name='vectors' AND type='table'"
    ).fetchone()
    if not exists:
        if s.db.execute("PRAGMA query_only").fetchone()[0]:
            return {}
        s.db.execute("""CREATE TABLE IF NOT EXISTS vectors(
            model TEXT NOT NULL, fingerprint TEXT NOT NULL, data TEXT NOT NULL,
            PRIMARY KEY(model,fingerprint))""")
    result = {
        k: tuple(json.loads(v))
        for k, v in s.db.execute("SELECT fingerprint,data FROM vectors WHERE model=?", (model,))
    }
    if len({len(v) for v in result.values()}) > 1:
        raise RuntimeError("mixed embedding widths in cache")
    return result


def prepare(s: Store, client: Encoder, rev: str | None = None, batch: int = 16) -> Prepared:
    if not 1 <= batch <= 128:
        raise ValueError("batch must be 1..128")
    rev = s.resolve(rev)
    rows = passages(s, rev)
    texts = list(dict.fromkeys(input_text(p) for p in rows))
    known = cache(s, client.key)
    missing = [x for x in texts if digest(x) not in known]
    pending = []
    width = len(next(iter(known.values()), ()))
    for n in range(0, len(missing), batch):
        group = missing[n : n + batch]
        for text, raw in zip(group, client.encode(group), strict=True):
            value = unit(raw)
            if width and len(value) != width:
                raise ValueError("embedding width changed")
            width = len(value)
            pending.append((client.key, digest(text), json.dumps(value)))
    if pending:
        with s.db:
            # Inference happens outside the lock. A different writer may have won.
            s.db.execute("BEGIN IMMEDIATE")
            stored = s.db.execute(
                "SELECT data FROM vectors WHERE model=? LIMIT 1", (client.key,)
            ).fetchone()
            if stored and len(json.loads(stored[0])) != width:
                raise ValueError("embedding width changed during preparation")
            s.db.executemany("INSERT OR IGNORE INTO vectors VALUES(?,?,?)", pending)
    return Prepared(rev, client.key, len(rows), len(texts), len(pending))


def nearest(
    s: Store,
    client: Encoder,
    query: str,
    *,
    rev: str | None = None,
    limit: int = 5,
    min_cosine: float = 0.4,
) -> list[tuple[Hit, float]]:
    if not 1 <= limit <= 100 or not -1 <= min_cosine <= 1:
        raise ValueError("invalid search bounds")
    if not query.strip() or len(query) > 2048:
        raise ValueError("expected a short query")
    rev = s.resolve(rev)
    known = cache(s, client.key)
    rows = passages(s, rev)
    keys = [digest(input_text(p)) for p in rows]
    if any(k not in known for k in keys):
        raise RuntimeError("run embed for this revision and model first")
    if not keys:
        return []
    try:
        values = client.encode([query])
        if not isinstance(values, list) or len(values) != 1:
            raise ValueError("expected one query embedding")
        q = unit(values[0])
        if len(q) != len(known[keys[0]]):
            raise ValueError("query embedding width changed")
    except (ValueError, OverflowError) as exc:
        raise ProviderError("invalid query embedding") from exc
    scores = [(p, cosine(q, known[k])) for p, k in zip(rows, keys, strict=True)]
    return sorted(
        (x for x in scores if x[1] >= min_cosine), key=lambda t: (-t[1], t[0].path, t[0].start)
    )[:limit]


@dataclass(frozen=True)
class Rank:
    passage: Hit
    lexical: int | None
    dense: int | None
    similarity: float | None
    score: float


def fuse(words: list[Hit], neighbors: list[tuple[Hit, float]], *, k: int = 20) -> list[Rank]:
    if k < 1:
        raise ValueError("k must be positive")
    if len({p.revision for p in words} | {p.revision for p, _ in neighbors}) > 1:
        raise ValueError("cannot mix snapshots")
    left = {p: i for i, p in enumerate(words, 1)}
    right = {p: i for i, (p, _) in enumerate(neighbors, 1)}
    cosine_by_hit = dict(neighbors)
    ranks = [
        Rank(
            p,
            left.get(p),
            right.get(p),
            cosine_by_hit.get(p),
            sum(1 / (k + r[p]) for r in (left, right) if p in r),
        )
        for p in left.keys() | right.keys()
    ]
    return sorted(
        ranks,
        key=lambda row: (-row.score, row.lexical or 999, row.passage.path, row.passage.start),
    )


def retrieve(
    s: Store,
    q: str,
    *,
    rev: str | None = None,
    client: Encoder | None = None,
    limit: int = 5,
    min_cosine: float = 0.4,
) -> list[Rank]:
    if not 1 <= limit <= 20:
        raise ValueError("limit must be 1..20")
    rev = s.resolve(rev)
    depth = min(100, limit * 4)
    words = search(s, q, rev=rev, limit=depth)
    close = nearest(s, client, q, rev=rev, limit=depth, min_cosine=min_cosine) if client else []
    if close:
        from .text import query_terms

        wanted = set(query_terms(q))
        if len(wanted) > 2:
            # A second vote for a single common term can swamp a cross-language hit.
            words = [p for p in words if len(set(query_terms(input_text(p))) & wanted) >= 2]
    return fuse(words, close, k=3)[:limit]
