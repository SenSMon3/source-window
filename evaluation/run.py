import json
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

from source_window.embeddings import Embeddings
from source_window.store import Store, search
from source_window.text import load_folder
from source_window.vectors import nearest, prepare, retrieve

ROOT = Path(__file__).resolve().parents[1]


def rank(hits, case):
    for i, h in enumerate(hits[:5], 1):
        if h.path == case["path"] and h.start <= case["line"] <= h.end:
            return i
    return None


def score(ranks):
    size = len(ranks)
    return {
        "top1": ranks.count(1),
        "top5": sum(v is not None for v in ranks),
        "mrr5": round(sum(1 / v if v else 0 for v in ranks) / size, 4),
        "size": size,
    }


class Memorized:
    """Only the query vector is shared between dense and hybrid evaluation."""

    def __init__(self, model):
        self.model = model
        self.key = model.key
        self.memo = {}

    def encode(self, values):
        key = tuple(values)
        if key not in self.memo:
            self.memo[key] = self.model.encode(values)
        return self.memo[key]


def evaluate(s, client=None, dataset="cases"):
    if dataset not in {"cases", "check"}:
        raise ValueError("unknown evaluation set")
    docs = load_folder(ROOT / "examples" / "v2")
    rev = s.publish(docs)
    cases = json.loads((ROOT / "evaluation" / (dataset + ".json")).read_text("utf-8"))
    if client:
        prepare(s, client)
        client = Memorized(client)
        for offset in range(0, len(cases), 12):
            questions = [item["query"] for item in cases[offset : offset + 12]]
            for question, vector in zip(questions, client.encode(questions), strict=True):
                client.memo[(question,)] = [vector]
    by = defaultdict(lambda: defaultdict(list))
    output = []
    for no, item in enumerate(cases, 1):
        assert s.source(item["path"], rev).excerpt(item["line"], item["line"]).strip()
        query = item["query"]
        sets = {"lexical": search(s, query)}
        if client:
            sets["dense"] = [p for p, c in nearest(s, client, query)]
            sets["hybrid"] = [x.passage for x in retrieve(s, query, client=client)]
        ranks = {key: rank(hits, item) for key, hits in sets.items()}
        for which in ("all", item["bucket"]):
            for key, r in ranks.items():
                by[which][key].append(r)
        output.append({"case": no, "rank": ranks})
    return {
        "revision": rev,
        "model": client.key if client else None,
        "summary": {g: {k: score(v) for k, v in metrics.items()} for g, metrics in by.items()},
        "cases": output,
    }


def main():
    p = ArgumentParser()
    p.add_argument("--model")
    p.add_argument("--model-version")
    p.add_argument("--base", default="http://127.0.0.1:8000/v1")
    p.add_argument("--set", choices=("cases", "check"), default="cases")
    p.add_argument("--db", default=":memory:")
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    with Store(a.db) as s:
        encoder = Embeddings(a.model, a.base, version=a.model_version) if a.model else None
        out = evaluate(s, encoder, a.set)
        out["dataset"] = a.set
    if a.output:
        a.output.write_text(json.dumps(out, indent=2) + "\n", "utf8")
    print(json.dumps(out["summary"], indent=2))


if __name__ == "__main__":
    main()
