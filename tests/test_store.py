import pytest

from source_window.store import Store, manifest, revision_id, search, table_name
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


def test_storage(tmp_path):
    db = tmp_path / "index.sqlite"
    with Store(db) as s:
        with pytest.raises(LookupError):
            s.resolve()
        a = Source("a.txt", "hello")
        rev = s.publish([a])
        assert s.publish([a]) == rev
        now = s.publish([a, Source("b.txt", "hello")])
        assert s.db.execute("select count(*) from documents").fetchone()[0] == 1
    with Store(db) as s:
        assert s.resolve() == now
        assert s.source("a.txt", rev) == a
        with pytest.raises(LookupError):
            s.source("b.txt", rev)


def test_atomicity():
    with Store(":memory:") as s:
        first = s.publish([Source("a", "before")])
        s.db.execute(
            "CREATE TRIGGER bad BEFORE INSERT ON entries WHEN new.path='b' BEGIN SELECT RAISE(ABORT, 'failed'); END"
        )
        import sqlite3

        with pytest.raises(sqlite3.IntegrityError):
            s.publish([Source("a", "after"), Source("b", "bad")])
        assert s.resolve() == first and s.source("a").text == "before"
        assert s.db.execute("select count(*) from documents").fetchone()[0] == 1


def test_diff_and_restore():
    with Store(":memory:") as s:
        a = s.publish([Source("x", "1"), Source("gone", "2")])
        b = s.publish([Source("x", "3"), Source("new", "2")])
        assert s.diff(a) == dict(added=["new"], removed=["gone"], edited=["x"])
        s.checkout(a)
        assert s.history() == [
            dict(id=b, current=0, documents=2),
            dict(id=a, current=1, documents=2),
        ]
        assert s.source("x").text == "1"
        with pytest.raises(LookupError):
            s.checkout("missing")
        assert s.resolve() == a


def test_separate_postings():
    with Store(":memory:") as s:
        r = s.publish([Source("a.md", "# Intro\n\nSummer wind\n\nWinter rain")])
        s.publish([Source("a.md", "No seasons here")])
        assert s.db.execute(f"SELECT count(*) FROM {table_name(r)}").fetchone()[0] == 2
    with pytest.raises(ValueError):
        table_name("foo;drop table documents")


def test_stable_old_hits():
    with Store(":memory:") as s:
        a = s.publish([Source("a", "invoice\n\nlate fee"), Source("b", "late fee")])
        hits = search(s, "late fee")
        assert [(h.path, h.start) for h in hits] == [("a", 3), ("b", 1)]
        s.publish([Source("c", "invoice\n\nchange")])
        assert search(s, "late fee") == []
        assert search(s, "late fee", rev=a) == hits


def test_fts_query_is_data():
    with Store(":memory:") as s:
        s.publish([Source("guide", "# 售后\n退款期限为七天。")])
        assert search(s, '退款* OR "X" (')[0].text == "退款期限为七天。"
        assert search(s, "售后")[0].heading == "售后"
        assert not search(s, "()***")
        with pytest.raises(ValueError):
            search(s, "a", limit=0)
        with pytest.raises(ValueError):
            search(s, "x" * 2049)


def test_question_scaffolding_is_not_evidence():
    with Store(":memory:") as s:
        s.publish(
            [Source("a", "修改发票抬头需要先作废原发票。"), Source("b", "Where can I log in?")]
        )
        assert not search(s, "退款到原支付方式需要多久？")
        assert not search(s, "Where can I buy headphones?")
        assert search(s, "修改发票")[0].path == "a"
