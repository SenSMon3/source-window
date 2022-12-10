import json
from pathlib import PurePosixPath

from .text import Source, digest


def manifest(docs: list[Source]) -> dict[str, str]:
    records = {}
    for d in docs:
        p = PurePosixPath(d.path)
        if (
            not d.path
            or d.path == "."
            or p.as_posix() != d.path
            or p.is_absolute()
            or ".." in p.parts
            or "\\" in d.path
            or "\x00" in d.path
        ):
            raise ValueError("use relative POSIX paths")
        if d.path in records:
            raise ValueError("duplicate document path")
        records[d.path] = d.key
    if not records:
        raise ValueError("cannot publish an empty snapshot")
    return records


def revision_id(records: dict[str, str]) -> str:
    return digest(json.dumps(records, sort_keys=True, separators=(",", ":")))[:20]
