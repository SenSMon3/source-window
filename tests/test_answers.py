import pytest

from source_window.answers import answer, choices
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


class Model:
    def __init__(self, result):
        self.result = result

    def choose(self, question, options):
        assert options == {"L1": "Refunds take five days."}
        return self.result


@pytest.mark.parametrize(
    "selection,status",
    [
        ("NONE", "abstained"),
        ("L1", "quoted"),
        ("L2", "invalid_choice"),
        ("refund", "invalid_choice"),
        ([], "invalid_choice"),
    ],
)
def test_controlled_selection(notes, selection, status):
    out = answer(notes, "refunds", selector=Model(selection))
    assert out.status == status
    if status == "quoted":
        assert out.citation.quote == "Refunds take five days."
    else:
        assert out.citation is None


def test_no_match_skips_model(notes):
    for q in ("honeybees", "the", "how do I"):
        assert answer(notes, q, selector=Model("L1")).status == "no_match"
    with pytest.raises(ValueError):
        answer(notes, "  ")
    assert answer(notes, "how many days for refunds").citation.start == 3
    assert answer(notes, "terms").status == "no_match"
