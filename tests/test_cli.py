import json

import pytest
from source_window.__main__ import main


def test_commands(tmp_path, capsys):
    def cli(*args):
        main(["--db", str(tmp_path / "db"), *args])
        return json.loads(capsys.readouterr().out)

    f = tmp_path / "notes.md"
    f.write_text("Late payments.")
    a = cli("index", str(tmp_path))["revision"]
    f.write_text("Late payments.\nEarly arrivals.")
    b = cli("index", str(tmp_path))["revision"]
    assert cli("diff", a)["edited"] == ["notes.md"]
    assert cli("history")[0]["id"] == b
    assert cli("checkout", a)["revision"] == a
    assert not cli("search", "early")
    assert cli("search", "early", "--revision", b)[0]["start"] == 1
    with pytest.raises(SystemExit):
        cli("checkout", "missing")
