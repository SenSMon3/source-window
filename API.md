# Local HTTP API

Start the service from the directory containing `library.sqlite` or set `SOURCE_WINDOW_DB`. The CLI is the only writer.

| Endpoint | Request body | Result |
| --- | --- | --- |
| GET /v1/revisions | none | IDs, document counts and active revision |
| POST /v1/search | `{"query":"payment method"}` | Ranked passages and component ranks |
| POST /v1/answer | `{"query":"How long do refunds take?"}` | A quote or an explicit abstention |
| POST /v1/check | `{"citation":{...}}` | Change status and exact matches |

Search and answer accept an optional `revision`. Check accepts an optional `target`. Omit either to use the current revision. To repeat the two-version example, start with v1 and leave the server running during the next import.

```python
import httpx
import subprocess

with httpx.Client(base_url="http://127.0.0.1:8314", trust_env=False) as api:
    q = {"query": "How long do refunds take?"}
    first = api.post("/v1/answer", json=q).raise_for_status().json()
    assert first["status"] == "quoted"
    subprocess.run(["source-window", "index", "examples/v2"], check=True)
    result = api.post("/v1/check", json={"citation": first["citation"]})
    print(result.raise_for_status().json()["status"])  # changed
```

## Model settings

Set these before starting Uvicorn. Both providers are optional.

| Variable | Default |
| --- | --- |
| SOURCE_WINDOW_EMBED_MODEL | unset, lexical ranking |
| SOURCE_WINDOW_EMBED_URL | http://127.0.0.1:11434 |
| SOURCE_WINDOW_CHAT_URL | unset, local word overlap |
| SOURCE_WINDOW_MODEL | local-chat |
| SOURCE_WINDOW_TOKEN | unset |

When embedding is enabled, run `source-window embed --model bge-m3` for every revision you query. Use `--revision ID` for a historical one. Replace the model argument with the server's configured tag. The first time v1 and v2 are embedded together, 17 of the 23 v2 passages can reuse a v1 vector.

## What to handle

A successful answer has status `quoted`, `no_match`, `abstained` or `invalid_choice`. Only the first includes a citation. An unknown revision gives HTTP 404, invalid input 422, an unavailable or malformed model response 502, and missing vectors 503. A changed quote has an empty matches list. The sample viewer shows the new line alongside the original for manual review.
