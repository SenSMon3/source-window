import json
from pathlib import Path

from evaluation.demo import export
from evaluation.run import score


def test_committed_viewer_matches_index():
    path = Path(__file__).resolve().parents[1] / "docs" / "records.js"
    payload = json.loads(
        path.read_text("utf8").strip().removeprefix("const RECORDS = ").removesuffix(";")
    )
    assert payload == export()


def test_committed_scores():
    folder = Path(__file__).resolve().parents[1] / "evaluation"
    for name in ("check", "cases"):
        result = json.loads((folder / f"result-{name}.json").read_text("utf8"))
        for k, v in result["summary"]["all"].items():
            assert score([row["rank"][k] for row in result["cases"]]) == v
        assert result["dataset"] == name
