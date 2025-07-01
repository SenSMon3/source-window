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


def test_saved(tmp_path, capsys):
    for args in (
        ["index", str(tmp_path)],
        ["search", "tax"],
        ["check", str(tmp_path / "old.json")],
    ):
        if args[0] == "index":
            (tmp_path / "terms.md").write_text("Tax receipt")
        main(["--db", str(tmp_path / "db"), *args])
        data = capsys.readouterr().out
        if args[0] == "search":
            (tmp_path / "old.json").write_text(data)
        if args[0] == "check":
            assert json.loads(data)[0]["status"] == "unchanged"


@pytest.mark.parametrize(
    "value",
    [
        [{}],
        ["text"],
        [dict(path="a", revision="r", start=True, end=1, quote="x")],
        [dict(path="a", revision="r", start=1, end=1, quote=None)],
    ],
)
def test_malformed_saved_file(tmp_path, value, capsys):
    f = tmp_path / "file.json"
    f.write_text(json.dumps(value))
    with pytest.raises(SystemExit):
        main(["--db", str(tmp_path / "db"), "check", str(f)])
    assert "Traceback" not in capsys.readouterr().err


def test_ranked_outputs(tmp_path, monkeypatch, capsys):
    class Encoder:
        key = "test"

        def encode(self, inputs):
            return [[0, 1] for _ in inputs]

    monkeypatch.setattr("source_window.ollama.Ollama", lambda *_: Encoder())
    (tmp_path / "a.md").write_text("Red apples")

    def cli(*args):
        main(["--db", str(tmp_path / "db"), *args])
        return json.loads(capsys.readouterr().out)

    cli("index", str(tmp_path))
    assert cli("embed")["computed"] == 1
    assert cli("search", "fruit", "--ranking", "dense")[0]["similarity"] == 1
    top = cli("search", "apples", "--ranking", "hybrid")[0]
    assert top["lexical"] == top["dense"] == 1
    assert cli("ask", "apples")["citation"]["quote"] == "Red apples"
