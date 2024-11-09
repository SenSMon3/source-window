import json
from pathlib import Path

from source_window.cite import Citation, follow_rename
from source_window.store import Store
from source_window.text import load_folder

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    (
        "Refund timing",
        "returns.md",
        4,
        "changed",
        "The old ten-day estimate is gone. Verify the new three-day limit before updating the answer.",
    ),
    (
        "Duplicate charge",
        "billing.md",
        4,
        "moved",
        "The words still match. An extra section at the top shifted this quote down four lines.",
    ),
    (
        "Sensor lights",
        "hardware.md",
        4,
        "renamed",
        "The old path disappeared. Exactly one new file has identical contents.",
    ),
    (
        "Ownership transfer",
        "transfers.md",
        3,
        "ambiguous",
        "Both sections now contain this sentence. The text alone cannot identify the right one.",
    ),
    (
        "Trial length",
        "trial.md",
        3,
        "removed",
        "The source file is gone and there is no identical copy in the new revision.",
    ),
    (
        "Password reset",
        "access.md",
        9,
        "unchanged",
        "The path, line number and quoted text all match the newer document.",
    ),
]


def export():
    with Store(":memory:") as db:
        a = db.publish(load_folder(ROOT / "examples" / "v1"))
        b = db.publish(load_folder(ROOT / "examples" / "v2"))
        items = []
        for title, path, line, status, reason in CASES:
            old = db.source(path, a)
            c = Citation(a, path, line, line, old.excerpt(line, line))
            check = follow_rename(db, c, b)
            if check.status != status:
                raise ValueError(title)
            target = check.matches[0].path if check.matches else path
            try:
                new = db.source(target, b).text
            except LookupError:
                new = None
            items.append(
                {
                    "title": title,
                    "path": path,
                    "line": line,
                    "quote": c.quote,
                    "status": check.status,
                    "reason": reason,
                    "before": old.text,
                    "after": new,
                    "target": target,
                    "matches": [x.start for x in check.matches],
                }
            )
        result = {"revisions": [a, b], "items": items}
        for group in ("cases", "check"):
            report = json.loads(
                (ROOT / "evaluation" / ("result-" + group + ".json")).read_bytes()
            )
            inputs = json.loads((ROOT / "evaluation" / (group + ".json")).read_bytes())
            assert report["revision"] == b
            result[group] = [
                dict(q, **r, excerpt=db.source(q["path"], b).excerpt(q["line"], q["line"]))
                for q, r in zip(inputs, report["cases"], strict=True)
            ]
        return result


if __name__ == "__main__":
    path = ROOT / "docs" / "records.js"
    path.parent.mkdir(exist_ok=True)
    path.write_text(
        "const RECORDS = " + json.dumps(export(), ensure_ascii=False, indent=2) + ";\n",
        encoding="utf8",
        newline="\n",
    )
