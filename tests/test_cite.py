from dataclasses import replace

import pytest
from source_window.cite import cite, verify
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
