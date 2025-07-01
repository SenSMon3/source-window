import argparse
import json
import sqlite3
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
        if a.ranking:
            from .ollama import Ollama
            from .vectors import nearest, retrieve

            client = Ollama(a.embed_model, a.embed_url)
            if a.ranking == "dense":
                return [
                    {"passage": asdict(h), "similarity": v}
                    for h, v in nearest(s, client, a.query, rev=a.revision, limit=a.limit)
                ]
            return [
                asdict(x)
                for x in retrieve(s, a.query, rev=a.revision, client=client, limit=a.limit)
            ]
        return [asdict(cite(s, h)) for h in search(s, a.query, rev=a.revision, limit=a.limit)]
    if a.command == "check":
        from .cite import Citation, follow_rename

        data = json.loads(a.file.read_text(encoding="utf-8-sig"))
        if not isinstance(data, list):
            raise ValueError("expected an array of citations")
        for item in data:
            if not isinstance(item, dict) or set(item) != {
                "path",
                "revision",
                "quote",
                "start",
                "end",
            }:
                raise ValueError("malformed citation object")
            if any(type(item[x]) is not int for x in ("start", "end")):
                raise ValueError("line numbers must be integers")
            if any(not isinstance(item[x], str) for x in ("path", "revision", "quote")):
                raise ValueError("invalid citation text")
        target = s.resolve(a.revision)
        return [asdict(follow_rename(s, Citation(**item), target)) for item in data]
    if a.command == "embed":
        from .ollama import Ollama
        from .vectors import prepare

        client = Ollama(a.model, a.base)
        return asdict(prepare(s, client, a.revision))
    if a.command == "ask":
        from .answers import answer
        from .ollama import Ollama
        from .provider import Selector

        client = Ollama(a.embed_model, a.embed_url) if a.embed_model else None
        selector = Selector(a.model, a.chat_url) if a.chat_url else None
        return asdict(answer(s, a.query, rev=a.revision, client=client, selector=selector))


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
    q.add_argument("--ranking", choices=("dense", "hybrid"))
    q.add_argument("--embed-model", default="bge-m3")
    q.add_argument("--embed-url", default="http://127.0.0.1:11434")
    check = sub.add_parser("check")
    check.add_argument("file", type=Path)
    check.add_argument("--revision")
    embed = sub.add_parser("embed")
    embed.add_argument("--revision")
    embed.add_argument("--model", default="bge-m3")
    embed.add_argument("--base", default="http://127.0.0.1:11434")
    ask = sub.add_parser("ask")
    ask.add_argument("query")
    ask.add_argument("--revision")
    ask.add_argument("--embed-model")
    ask.add_argument("--embed-url", default="http://127.0.0.1:11434")
    ask.add_argument("--chat-url")
    ask.add_argument("--model", default="local-chat")
    return p


def main(argv=None):
    p = parser()
    a = p.parse_args(argv)
    try:
        with Store(a.db) as store:
            print(json.dumps(run(store, a), ensure_ascii=False, indent=2))
    except (LookupError, ValueError, OSError, RuntimeError, TypeError, sqlite3.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
