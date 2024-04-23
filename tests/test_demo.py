from evaluation.demo import export


def test_drift_cases():
    data = export()
    assert data["revisions"][0] != data["revisions"][1]
    cases = {x["status"]: x for x in data["items"]}
    assert len(cases) == 6
    assert len(cases["ambiguous"]["matches"]) == 2
    assert cases["moved"]["matches"] == [8]
    assert cases["removed"]["after"] is None
