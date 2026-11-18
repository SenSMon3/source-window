import json
from urllib.parse import urlsplit

import httpx


class ProviderError(RuntimeError):
    pass


def unique(items):
    if len(items) != len(dict(items)):
        raise ValueError("duplicate fields")
    return dict(items)


def nonfinite(_):
    raise ValueError("non-finite number")


def base_url(url: str) -> str:
    parsed = urlsplit(url)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username is not None
        or parsed.fragment
        or parsed.query
    ):
        raise ValueError("invalid provider endpoint")
    return url.rstrip("/")


def call(
    url: str,
    body: dict | None = None,
    *,
    transport=None,
    token: str | None = None,
    max_bytes: int = 8_000_000,
) -> dict:
    headers = {"Authorization": "Bearer " + token} if token else {}
    try:
        with httpx.Client(
            trust_env=False, follow_redirects=False, transport=transport, timeout=90
        ) as c:
            with c.stream(
                "GET" if body is None else "POST", url, json=body, headers=headers
            ) as r:
                if r.status_code != 200:
                    raise ProviderError(f"provider returned HTTP {r.status_code}")
                data = bytearray()
                for b in r.iter_bytes():
                    if len(data) + len(b) > max_bytes:
                        raise ProviderError("provider response too large")
                    data.extend(b)
        result = json.loads(
            data.decode("utf-8"), object_pairs_hook=unique, parse_constant=nonfinite
        )
        if not isinstance(result, dict) or "error" in result:
            raise ProviderError("expected a JSON object")
        return result
    except (ValueError, httpx.HTTPError, RecursionError) as exc:
        raise ProviderError("invalid or unavailable provider response") from exc
