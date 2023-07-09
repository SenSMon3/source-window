from pathlib import Path

from source_window.cite import cite, follow_rename
from source_window.store import Store, search
from source_window.text import load_folder


def test_examples():
    root = Path(__file__).resolve().parents[1] / "examples"
    with Store(":memory:") as s:
        a = s.publish(load_folder(root / "v1"))
        b = s.publish(load_folder(root / "v2"))
        assert s.diff(a, b) == {
            "added": ["privacy.md", "sensors.md"],
            "removed": ["hardware.md", "trial.md"],
            "edited": ["billing.md", "returns.md", "transfers.md"],
        }
        for q, expected in [
            ("duplicate card", "moved"),
            ("refunds", "changed"),
            ("password", "unchanged"),
            ("trial", "removed"),
            ("amber", "renamed"),
        ]:
            h = search(s, q, rev=a)[0]
            assert follow_rename(s, cite(s, h)).status == expected
