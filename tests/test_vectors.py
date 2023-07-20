import pytest
from source_window.vectors import cosine, unit


@pytest.mark.parametrize(
    "bad", [[], [0, 0], [1, float("inf")], [float("nan")], [True], [1e308]]
)
def test_vector_rejected(bad):
    with pytest.raises(ValueError):
        unit(bad)


def test_cosine():
    assert cosine(unit([3, 4]), unit([0, 5])) == pytest.approx(0.8)
    with pytest.raises(ValueError):
        cosine(unit([1]), unit([1, 2]))
