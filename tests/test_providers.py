import httpx
import pytest
from source_window.http import ProviderError, base_url, call


def reject(status, content):
    return httpx.MockTransport(lambda r: httpx.Response(status, content=content))


@pytest.mark.parametrize(
    "url", ["file:///tmp/x", "https://key@host", "https://host?x=1", "http:foo", "/path"]
)
def test_bad_base(url):
    with pytest.raises(ValueError):
        base_url(url)


@pytest.mark.parametrize(
    "status,content",
    [(302, b"{}"), (429, b"quota"), (200, b"no"), (200, b"[]"), (200, b"{" + b" " * 10 + b"}")],
)
def test_no_unexpected_bodies(status, content):
    with pytest.raises(ProviderError):
        call("https://test.invalid", transport=reject(status, content), max_bytes=5)
