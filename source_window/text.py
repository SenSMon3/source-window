import re
import unicodedata
from dataclasses import dataclass
from hashlib import sha256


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
