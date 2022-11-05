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
