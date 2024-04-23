import pytest
from source_window.answers import choices
from source_window.store import Store
from source_window.text import Source
from source_window.vectors import retrieve


@pytest.fixture
def notes():
    with Store(":memory:") as s:
        s.publish(
            [
                Source(
                    "a",
                    "# Terms\nTwo lines here.\nRefunds take five days.\n\n" + "refunds" * 80,
                )
            ]
        )
        yield s


def test_options(notes):
    options = choices(notes, retrieve(notes, "refunds"), "refunds")
    assert list(options) == ["L1"]
    assert options["L1"].start == 3
    assert options["L1"].quote == "Refunds take five days."
