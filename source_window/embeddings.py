import json

from .http import ProviderError, base_url, call


class Embeddings:
    """Local /v1 endpoint. Pin a revision if the server cannot report one."""

    def __init__(self, model, base="http://127.0.0.1:8000/v1", *, version=None, transport=None):
        if not isinstance(model, str) or not model.strip():
            raise ValueError("specify the embedding model")
        self.model = model
        self.base = base_url(base)
        self.version = version
        self.transport = transport
        self.key = self.identity()

    def identity(self):
        data = call(self.base + "/models", transport=self.transport)
        entries = data.get("data")
        if not isinstance(entries, list) or "error" in data:
            raise ProviderError("invalid model inventory")
        matches = [m for m in entries if isinstance(m, dict) and m.get("id") == self.model]
        if len(matches) != 1:
            raise ProviderError("expected exactly one matching embedding model")
        record = matches[0]
        for field in ("digest", "revision", "version"):
            if field in record:
                value = record[field]
                break
        else:
            field, value = "local", self.version
        if not isinstance(value, str) or not value.strip():
            raise ProviderError("no model revision available; supply a fixed embedding version")
        scope = json.dumps([self.base, self.model, field], separators=(",", ":"))
        return "embeddings:" + scope + "@" + value

    def encode(self, texts: list[str]) -> list[list[float]]:
        if self.key != self.identity():
            raise ProviderError("embedding model changed")
        output = call(
            self.base + "/embeddings",
            {"model": self.model, "input": texts},
            transport=self.transport,
        )
        if "error" in output or output.get("model", self.model) != self.model:
            raise ProviderError("unexpected embedding response")
        rows = output.get("data")
        if output.get("truncated") or not isinstance(rows, list) or len(rows) != len(texts):
            raise ProviderError("invalid embedding batch")
        by_index = {}
        for row in rows:
            if not isinstance(row, dict) or row.get("truncated"):
                raise ProviderError("invalid embedding row")
            index, vector = row.get("index"), row.get("embedding")
            if (
                type(index) is not int
                or not 0 <= index < len(rows)
                or index in by_index
                or not isinstance(vector, list)
                or not vector
            ):
                raise ProviderError("invalid embedding row")
            by_index[index] = vector
        if self.key != self.identity():
            raise ProviderError("embedding model changed")
        return [by_index[i] for i in range(len(rows))]
