import json
import re
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .text import Source, digest, split, terms


def manifest(docs: list[Source]) -> dict[str, str]:
    records = {}
    for d in docs:
        p = PurePosixPath(d.path)
        if (
            not d.path
            or d.path == "."
            or p.as_posix() != d.path
            or p.is_absolute()
            or ".." in p.parts
            or "\\" in d.path
            or "\x00" in d.path
        ):
            raise ValueError("use relative POSIX paths")
        if d.path in records:
            raise ValueError("duplicate document path")
        records[d.path] = d.key
    if not records:
        raise ValueError("cannot publish an empty snapshot")
    return records


def revision_id(records: dict[str, str]) -> str:
    return digest(json.dumps(records, sort_keys=True, separators=(",", ":")))[:20]


_SCHEMA = """
CREATE TABLE IF NOT EXISTS documents(hash TEXT PRIMARY KEY, body TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS revisions(id TEXT PRIMARY KEY, manifest TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS entries(
    revision TEXT NOT NULL REFERENCES revisions(id),
    path TEXT NOT NULL,
    hash TEXT NOT NULL REFERENCES documents(hash),
    PRIMARY KEY(revision, path)
);
CREATE TABLE IF NOT EXISTS active(
    pin INTEGER PRIMARY KEY CHECK(pin=1), revision TEXT NOT NULL REFERENCES revisions(id)
);
"""


_LOCK_TIMEOUT = 10


def _enable_wal(db: sqlite3.Connection):
    # SQLite may skip its busy handler when two first-time writers upgrade the journal.
    deadline = time.monotonic() + _LOCK_TIMEOUT
    while True:
        try:
            db.execute("PRAGMA journal_mode=WAL").fetchone()
            return
        except sqlite3.OperationalError as exc:
            remaining = deadline - time.monotonic()
            if exc.sqlite_errorcode != sqlite3.SQLITE_BUSY or remaining <= 0:
                raise
            time.sleep(min(remaining, 0.01))


class Store:
    def __init__(self, path: Path | str, *, readonly=False):
        if readonly:
            uri = Path(path).resolve().as_uri() + "?mode=ro"
            self.db = sqlite3.connect(uri, uri=True, timeout=_LOCK_TIMEOUT)
        else:
            self.db = sqlite3.connect(path, timeout=_LOCK_TIMEOUT)
        try:
            self.db.row_factory = sqlite3.Row
            self.db.execute("PRAGMA foreign_keys=ON")
            if readonly:
                self.db.execute("PRAGMA query_only=ON")
            else:
                _enable_wal(self.db)
                self.db.executescript(_SCHEMA)
        except BaseException:
            self.db.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()

    def _point(self, rev: str):
        self.db.execute("INSERT OR REPLACE INTO active VALUES (1,?)", (rev,))

    def publish(self, docs: list[Source]) -> str:
        records = manifest(docs)
        rev = revision_id(records)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            existing = self.db.execute(
                "SELECT manifest FROM revisions WHERE id=?", (rev,)
            ).fetchone()
            if existing:
                if json.loads(existing[0]) != records:
                    raise RuntimeError("revision collision")
            else:
                self.db.execute(
                    "INSERT INTO revisions VALUES (?,?)",
                    (rev, json.dumps(records, sort_keys=True)),
                )
                for doc in docs:
                    self.db.execute(
                        "INSERT OR IGNORE INTO documents VALUES (?,?)", (doc.key, doc.text)
                    )
                    self.db.execute(
                        "INSERT INTO entries VALUES (?,?,?)", (rev, doc.path, doc.key)
                    )
                self._index(rev, docs)
            self._point(rev)
        return rev

    def resolve(self, rev: str | None = None) -> str:
        if rev is None:
            row = self.db.execute("SELECT revision FROM active").fetchone()
        else:
            row = self.db.execute("SELECT id FROM revisions WHERE id=?", (rev,)).fetchone()
        if not row:
            raise LookupError("unknown or missing revision")
        return row[0]

    def source(self, path: str, rev: str | None = None) -> Source:
        row = self.db.execute(
            """SELECT d.body FROM entries AS e JOIN documents AS d ON d.hash=e.hash
                    WHERE e.revision=? AND e.path=?""",
            (self.resolve(rev), path),
        ).fetchone()
        if not row:
            raise LookupError("unknown source")
        return Source(path, row[0])

    def history(self) -> list[dict]:
        rows = self.db.execute("""SELECT r.id, r.id=a.revision AS current, count(*) AS documents
            FROM revisions r JOIN entries e ON e.revision=r.id CROSS JOIN active a
            GROUP BY r.id ORDER BY r.rowid DESC""")
        return [dict(r) for r in rows]

    def checkout(self, rev: str) -> str:
        with self.db:
            self._point(self.resolve(rev))
        return rev

    def files(self, rev: str | None = None) -> dict[str, str]:
        return dict(
            self.db.execute(
                "SELECT path,hash FROM entries WHERE revision=? ORDER BY path",
                (self.resolve(rev),),
            )
        )

    def diff(self, before: str, after: str | None = None) -> dict[str, list[str]]:
        a, b = self.files(before), self.files(after)
        return {
            "added": sorted(b.keys() - a.keys()),
            "removed": sorted(a.keys() - b.keys()),
            "edited": sorted(p for p in a.keys() & b.keys() if a[p] != b[p]),
        }

    def _index(self, rev: str, docs: list[Source]):
        table = table_name(rev)
        self.db.execute(f"""CREATE VIRTUAL TABLE {table} USING fts5(
            title, content, path UNINDEXED, start UNINDEXED, end UNINDEXED,
            heading UNINDEXED, raw UNINDEXED)""")

        def rows():
            for doc in sorted(docs, key=lambda d: d.path):
                for p in split(doc.text):
                    yield (
                        " ".join(terms(p.heading)),
                        " ".join(terms(p.text)),
                        doc.path,
                        p.start,
                        p.end,
                        p.heading,
                        p.text,
                    )

        self.db.executemany(f"INSERT INTO {table} VALUES (?,?,?,?,?,?,?)", rows())


def table_name(rev: str) -> str:
    if not re.fullmatch("[a-f0-9]{20}", rev):
        raise ValueError("invalid revision")
    return "fts_" + rev


@dataclass(frozen=True)
class Hit:
    revision: str
    path: str
    start: int
    end: int
    heading: str
    text: str


def hit(rev: str, row) -> Hit:
    return Hit(rev, row["path"], row["start"], row["end"], row["heading"], row["raw"])


def search(store: Store, query: str, *, rev: str | None = None, limit: int = 5) -> list[Hit]:
    rev = store.resolve(rev)
    if not 1 <= limit <= 100:
        raise ValueError("limit must be 1..100")
    if len(query) > 2048:
        raise ValueError("query too long")
    from .text import query_terms

    words = query_terms(query)[:64]
    if not words:
        return []
    table = table_name(rev)
    expr = " OR ".join('"' + w + '"' for w in words)
    rows = store.db.execute(
        f"""SELECT path,start,end,heading,raw FROM {table}
        WHERE {table} MATCH ? ORDER BY bm25({table},1.3,1), path,start LIMIT ?""",
        (expr, limit),
    )
    return [hit(rev, r) for r in rows]
