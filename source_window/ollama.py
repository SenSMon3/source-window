from .http import ProviderError, base_url, call


class Ollama:
    def __init__(self, model="bge-m3", base="http://127.0.0.1:11434", *, transport=None):
        self.base = base_url(base)
        self.transport = transport
        self.model = model if ":" in model.split("/")[-1] else model + ":latest"
        self.key = self.identity()

    def identity(self):
        data = call(self.base + "/api/tags", transport=self.transport)
        if not isinstance(data.get("models"), list):
            raise ProviderError("malformed model inventory")
        for item in data["models"]:
            if (
                isinstance(item, dict)
                and item.get("name") == self.model
                and isinstance(item.get("digest"), str)
                and item["digest"]
            ):
                return "ollama:" + self.model + "@" + item["digest"]
        raise ProviderError("embedding model not listed by Ollama")

    def encode(self, texts: list[str]) -> list[list[float]]:
        if self.key != self.identity():
            raise ProviderError("embedding model changed")
        data = call(
            self.base + "/api/embed",
            {"model": self.model, "input": texts, "truncate": False},
            transport=self.transport,
        )
        vectors = data.get("embeddings")
        if (
            not isinstance(vectors, list)
            or len(vectors) != len(texts)
            or not all(isinstance(x, list) for x in vectors)
        ):
            raise ProviderError("invalid embedding batch")
        if self.key != self.identity():
            raise ProviderError("embedding model changed")
        return vectors
