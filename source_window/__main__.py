import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .cite import cite
from .store import Store, search
from .text import load_folder


def run(s: Store, a):
    if a.command == "index":
        rev = s.publish(load_folder(a.folder))
        return {"revision": rev, "files": s.files(rev)}
    if a.command == "history":
        return s.history()
    if a.command == "checkout":
        return {"revision": s.checkout(a.revision)}
    if a.command == "diff":
        return s.diff(a.before, a.after)
    if a.command == "search":
        return [asdict(cite(s, h)) for h in search(s, a.query, rev=a.revision, limit=a.limit)]
    if a.command == "check":
        from .cite import Citation, follow_rename

        data = json.loads(a.file.read_text(encoding="utf-8-sig"))
        if not isinstance(data, list):
            raise ValueError("expected an array of citations")
        return [asdict(follow_rename(s, Citation(**item), a.revision)) for item in data]
    if a.command == "embed":
        from .embeddings import Embeddings
        from .vectors import prepare

        client = Embeddings(a.model, a.base, version=a.model_version)
        return asdict(prepare(s, client, a.revision))


def parser():
    p = argparse.ArgumentParser(prog="source-window")
    p.add_argument("--db", type=Path, default=Path("library.sqlite"))
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("index").add_argument("folder", type=Path)
    sub.add_parser("history")
    sub.add_parser("checkout").add_argument("revision")
    d = sub.add_parser("diff")
    d.add_argument("before")
    d.add_argument("after", nargs="?")
    q = sub.add_parser("search")
    q.add_argument("query")
    q.add_argument("--revision")
    q.add_argument("--limit", type=int, default=5)
    check = sub.add_parser("check")
    check.add_argument("file", type=Path)
    check.add_argument("--revision")
    embed = sub.add_parser("embed")
    embed.add_argument("--revision")
    embed.add_argument("--model", required=True)
    embed.add_argument("--model-version")
    embed.add_argument("--base", default="http://127.0.0.1:8000/v1")
    return p


def main(argv=None):
    p = parser()
    a = p.parse_args(argv)
    try:
        with Store(a.db) as store:
            print(json.dumps(run(store, a), ensure_ascii=False, indent=2))
    except (LookupError, ValueError, OSError, RuntimeError, TypeError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
