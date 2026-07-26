import json

import pytest

from source_window import cite
from source_window.__main__ import main, parser, run
from source_window.store import Store
from source_window.text import Source


def test_check_does_not_follow_an_interleaved_checkout(tmp_path, monkeypatch):
    path = tmp_path / "collection.db"
    file = tmp_path / "saved.json"
    with Store(path) as reader, Store(path) as writer:
        old = writer.publish([Source("a", "old")])
        new = writer.publish([Source("a", "new")])
        quote = dict(path="a", revision=old, quote="old", start=1, end=1)
        file.write_text(json.dumps([quote, quote]))
        follow = cite.follow_rename

        def switch(*args):
            result = follow(*args)
            writer.checkout(old)
            return result

        monkeypatch.setattr(cite, "follow_rename", switch)
        result = run(reader, parser().parse_args(["check", str(file)]))
        assert [x["target"] for x in result] == [new, new]
        assert [x["status"] for x in result] == ["changed", "changed"]
        assert writer.resolve() == old


def test_missing_database_parent_is_a_cli_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--db", str(tmp_path / "missing" / "index.db"), "history"])
    assert exc.value.code == 2 and "Traceback" not in capsys.readouterr().err
