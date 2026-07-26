from dataclasses import replace

import pytest

from source_window.cite import cite, follow_rename, inspect, verify
from source_window.store import Store, search
from source_window.text import Source


@pytest.fixture
def lib():
    with Store(":memory:") as s:
        s.publish([Source("refund.md", "# Policy\nKeep the receipt.\nAllow 7 days.")])
        yield s


def test_exact(lib):
    h = search(lib, "receipt")[0]
    c = cite(lib, h, 3, 3)
    assert c.quote == "Allow 7 days."
    assert verify(lib, c)
    assert not verify(lib, replace(c, quote="Allow 8 days."))
    assert not verify(lib, replace(c, revision="missing"))
    assert not verify(lib, replace(c, start=1))
    with pytest.raises(ValueError):
        cite(lib, h, 1, 3)
    with pytest.raises(ValueError):
        cite(lib, replace(h, text="wrong"))


@pytest.mark.parametrize(
    "text,state",
    [
        ("# Policy\n\nAllow 7 days.", "unchanged"),
        ("Allow 7 days.", "moved"),
        ("Allow 8 days.", "changed"),
        ("Allow 7 days.\nAllow 7 days.", "ambiguous"),
        ("Do not: Allow 7 days.", "changed"),
    ],
)
def test_drift(lib, text, state):
    c = cite(lib, search(lib, "receipt")[0], 3, 3)
    lib.publish([Source(c.path, text)])
    check = inspect(lib, c)
    assert check.status == state
    assert all(verify(lib, x) for x in check.matches)
    assert inspect(lib, replace(c, quote="bad")).status == "invalid"


def test_multiline(lib):
    c = cite(lib, search(lib, "receipt")[0])
    lib.publish([Source(c.path, "# Rules\n\n" + c.quote)])
    assert inspect(lib, c).matches[0].start == 3
    assert inspect(lib, c).matches[0].end == 4


def test_exact_rename_only(lib):
    c = cite(lib, search(lib, "receipt")[0])
    body = lib.source(c.path).text
    lib.publish([Source("new", body)])
    assert inspect(lib, c).status == "removed"
    assert follow_rename(lib, c).status == "renamed"
    lib.publish([Source("new", body), Source("copy", body)])
    assert follow_rename(lib, c).status == "ambiguous"
    lib.publish([Source("new", body + "edit")])
    assert follow_rename(lib, c).status == "removed"
