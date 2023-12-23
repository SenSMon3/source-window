from evaluation.run import evaluate, rank, score
from source_window.store import Hit, Store


def test_passage_coverage():
    h = Hit("rev", "a", 4, 5, "", "first\nlast")
    assert rank([h], dict(path="a", line=4)) == 1
    assert rank([h], dict(path="a", line=6)) is None
    assert score([1, None, 2]) == dict(top1=1, top5=2, mrr5=0.5, size=3)


def test_eval():
    with Store(":memory:") as s:
        run = evaluate(s)
    result = run["summary"]["all"]["lexical"]
    assert result["size"] == 24 and result["top5"] >= 8
