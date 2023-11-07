import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .answers import answer
from .cite import Citation, follow_rename
from .http import ProviderError
from .embeddings import Embeddings
from .provider import Selector
from .store import Store
from .vectors import retrieve


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Query(Input):
    query: str = Field(min_length=1, max_length=2048)
    revision: str | None = Field(None, max_length=20)


def create_app(path: Path | str, *, encoder=None, selector=None):
    app = FastAPI(title="Source Window", docs_url=None, redoc_url=None)

    @app.exception_handler(LookupError)
    def lookup(request: Request, exc):
        return JSONResponse({"error": "unknown revision or document"}, 404)

    @app.exception_handler(ProviderError)
    def provider_error(request: Request, exc):
        return JSONResponse({"error": "invalid or unavailable model response"}, 502)

    @app.exception_handler(RuntimeError)
    def not_ready(request: Request, exc):
        return JSONResponse({"error": "embedding index unavailable"}, 503)

    @app.exception_handler(ValueError)
    def invalid(request: Request, exc):
        return JSONResponse({"error": "invalid input"}, 422)

    @app.get("/v1/revisions")
    def history():
        with Store(path) as s:
            return s.history()

    @app.post("/v1/search")
    def ranked(q: Query):
        with Store(path) as s:
            rev = s.resolve(q.revision)
            return {"revision": rev, "hits": retrieve(s, q.query, rev=rev, client=encoder)}

    @app.post("/v1/answer")
    def ask(q: Query):
        with Store(path) as s:
            return answer(s, q.query, rev=q.revision, client=encoder, selector=selector)

    @app.post("/v1/check")
    def verify(c: CheckInput):
        with Store(path) as s:
            return follow_rename(s, Citation(**c.citation.model_dump()), c.target)

    return app


class Quote(Input):
    revision: str = Field(min_length=20, max_length=20)
    path: str = Field(min_length=1, max_length=1024)
    start: int = Field(ge=1)
    end: int = Field(ge=1)
    quote: str = Field(min_length=1, max_length=65536)


class CheckInput(Input):
    citation: Quote
    target: str | None = Field(None, max_length=20)


def factory():
    db = Path(os.getenv("SOURCE_WINDOW_DB", "library.sqlite"))
    if not db.is_file():
        raise RuntimeError("run index before serving")
    with Store(db) as s:
        s.resolve()
    embed_model = os.getenv("SOURCE_WINDOW_EMBED_MODEL")
    base = os.getenv("SOURCE_WINDOW_CHAT_URL")
    encoder = (
        Embeddings(
            embed_model,
            os.getenv("SOURCE_WINDOW_EMBED_URL", "http://127.0.0.1:8000/v1"),
            version=os.getenv("SOURCE_WINDOW_EMBED_VERSION"),
        )
        if embed_model
        else None
    )
    selector = Selector(os.getenv("SOURCE_WINDOW_MODEL", "local-chat"), base) if base else None
    return create_app(db, encoder=encoder, selector=selector)
