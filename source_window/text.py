import re
import unicodedata
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path


def digest(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def lines(text: str) -> list[str]:
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


@dataclass(frozen=True)
class Source:
    path: str
    text: str

    @property
    def key(self):
        return digest(self.text)

    def excerpt(self, first: int, last: int) -> str:
        rows = lines(self.text)
        if not 1 <= first <= last <= len(rows):
            raise ValueError("line outside document")
        return "\n".join(rows[first - 1 : last])


@dataclass(frozen=True)
class Passage:
    heading: str
    start: int
    end: int
    text: str


def split(text: str, max_chars: int = 640) -> list[Passage]:
    """Never split a single line or count a heading as evidence."""
    if max_chars < 1:
        raise ValueError("max_chars must be positive")
    rows = lines(text)
    headings = {}
    blocks = []
    start = None
    size = 0

    def flush(i):
        nonlocal start, size
        if start is not None:
            blocks.append(
                Passage(
                    " / ".join(headings.values()),
                    start,
                    i - 1,
                    "\n".join(rows[start - 1 : i - 1]),
                )
            )
        start, size = None, 0

    for i, line in enumerate(rows, 1):
        title = re.match(r"^(#{1,6})\s+(.+)$", line)
        if title:
            flush(i)
            depth = len(title[1])
            headings = {k: v for k, v in headings.items() if k < depth}
            headings[depth] = title[2].strip()
        elif not line.strip():
            flush(i)
        else:
            if size + len(line) > max_chars:
                flush(i)
            if start is None:
                start = i
            size += len(line) + 1
    flush(len(rows) + 1)
    return blocks


_WORDS = re.compile(r"[\u3400-\u9fff]+|[^\W_\u3400-\u9fff]+")


def terms(value: str) -> list[str]:
    """Use the same transform at search and index time."""
    result = []
    for word in _WORDS.findall(unicodedata.normalize("NFKC", value).casefold()):
        if len(word) > 1 and "\u3400" <= word[0] <= "\u9fff":
            result.extend(word[n : n + 2] for n in range(len(word) - 1))
        else:
            result.append(word)
    return result


def load_folder(
    folder: Path, *, byte_limit: int = 2_000_000, total_limit: int = 32_000_000
) -> list[Source]:
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError("expected a document directory")
    docs = []
    used = 0
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if path.suffix.lower() not in {".txt", ".md"} or not path.is_file():
            continue
        if any(i.startswith(".") for i in relative.parts):
            continue
        if path.is_symlink() or any(
            p.is_symlink() for p in path.parents if p != folder and p.is_relative_to(folder)
        ):
            continue
        with path.open("rb") as f:
            raw = f.read(byte_limit + 1)
        used += len(raw)
        if len(raw) > byte_limit or used > total_limit:
            raise ValueError("collection exceeds size limit")
        text = raw.decode("utf-8-sig")
        if "\x00" in text:
            raise ValueError(f"binary document: {relative}")
        docs.append(Source(relative.as_posix(), "\n".join(lines(text))))
    if not docs:
        raise ValueError("no .md or .txt files found")
    return docs


_COMMON = set(
    (
        "how when who which where why what could can why will do did does is am are was were "
        "my i of to and if a an it in by on the for or with about this from me we has have be "
        "you we your our as at would should that its after then need "
        "需要 怎么 如何 哪些 什么 什么时候 多久 可以 哪里 能否 是否 一个 为什么"
    ).split()
)


def query_terms(q: str) -> list[str]:
    return list(dict.fromkeys(t for t in terms(q) if t not in _COMMON))
