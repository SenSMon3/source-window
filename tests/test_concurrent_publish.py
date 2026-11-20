import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from functools import partial
from threading import Barrier

import pytest

from source_window.cite import cite
from source_window.store import Store, search
from source_window.text import Source


def test_wal_setup_retries_a_real_reserved_lock(tmp_path, monkeypatch):
    path = tmp_path / "first.db"
    with closing(sqlite3.connect(path)) as peer:
        peer.execute("BEGIN IMMEDIATE")

        class Contended(sqlite3.Connection):
            def execute(self, sql, *args):
                try:
                    return super().execute(sql, *args)
                except sqlite3.OperationalError as error:
                    # Release the competing writer only once SQLite has reported real contention.
                    assert error.sqlite_errorcode == sqlite3.SQLITE_BUSY
                    peer.commit()
                    raise

        monkeypatch.setattr(sqlite3, "connect", partial(sqlite3.connect, factory=Contended))
        with Store(path) as store:
            assert not peer.in_transaction
            assert store.db.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
            assert store.publish([Source("policy.md", "One week")]) == store.resolve()


def test_wal_setup_preserves_busy_error_when_wait_budget_expires(tmp_path, monkeypatch):
    path = tmp_path / "locked.db"
    monkeypatch.setattr("source_window.store._LOCK_TIMEOUT", 0)
    with closing(sqlite3.connect(path)) as peer:
        peer.execute("BEGIN IMMEDIATE")
        with pytest.raises(sqlite3.OperationalError) as error:
            Store(path)
        assert error.value.sqlite_errorcode == sqlite3.SQLITE_BUSY
        assert peer.in_transaction


def test_failed_setup_closes_the_connection(tmp_path, monkeypatch):
    path = tmp_path / "invalid.db"
    path.write_bytes(b"not a database" * 20)
    with closing(sqlite3.connect(path)) as connection:
        monkeypatch.setattr(sqlite3, "connect", lambda *args, **kwargs: connection)
        with pytest.raises(sqlite3.DatabaseError) as error:
            Store(path)
        assert error.value.sqlite_errorcode == sqlite3.SQLITE_NOTADB
        with pytest.raises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")


def test_concurrent_first_imports_keep_each_distinct_fts_snapshot(tmp_path):
    path = tmp_path / "collection.db"
    terms = ["3", "5", "7", "3"]
    gate = Barrier(len(terms), timeout=10)

    def publish(term):
        gate.wait()
        with Store(path) as writer:
            return writer.publish(
                [Source("returns.md", f"# Returns\nRefunds take {term} days.")]
            )

    with ThreadPoolExecutor(max_workers=len(terms)) as pool:
        revisions = list(pool.map(publish, terms))

    assert revisions[0] == revisions[-1]
    with Store(path, readonly=True) as reader:
        assert len(reader.history()) == len(set(terms))
        assert reader.resolve() in revisions
        for rev, term in zip(revisions, terms, strict=True):
            (hit,) = search(reader, "refunds", rev=rev)
            quote = cite(reader, hit)
            assert (quote.revision, quote.start, quote.quote) == (
                rev,
                2,
                f"Refunds take {term} days.",
            )
