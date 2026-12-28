# Source Window

Save citations from Markdown and text files, then check them against a later revision. Each citation includes the file path, line range, exact text and revision ID.

[简体中文](README.zh-CN.md) · [Demo](https://sensmon3.github.io/source-window/) · [HTTP API](API.md)

## Check a citation

Use Python 3.11+ with SQLite FTS5. Run these commands in the repository root. The default search works offline.

```sh
python -m pip install .
source-window index examples/v1
source-window search "refunds" --limit 1 > saved.json
source-window index examples/v2
source-window check saved.json
```

The saved passage covers [lines 4–5 of returns.md](examples/v1/returns.md?plain=1#L4-L5). In [v2](examples/v2/returns.md?plain=1#L4-L5), the refund period changed from ten business days to three. `check` reports `"status": "changed"` and an empty `matches` array.

To quote the current policy, run `source-window ask "How long do refunds take?"`.

> Refunds reach the original payment method within three business days.

### Reading the results

`check` prints one result per citation. It can exit successfully even if the text changed. In a script, read the `status` field.

| Status | Meaning |
| --- | --- |
| `unchanged` | The original lines still match. |
| `moved` | One exact match elsewhere in the same file. |
| `renamed` | The old path is gone. One other file has the same contents. |
| `ambiguous` | Several locations match. |
| `changed` | The file exists but the quoted lines no longer match anywhere in it. |
| `removed` | The file is gone and no identical copy remains. |
| `invalid` | The citation fails against its own source revision. |

A match only checks the text. Read the surrounding heading before accepting a moved quote. The [refund example](https://sensmon3.github.io/demos/refund/?lang=en) shows a draft that still cites the old policy.

## Revisions

By default the CLI keeps `library.sqlite` in the working directory. Put it outside the indexed folder. To choose a different database, pass `--db PATH` before the subcommand.

- `history` lists revision IDs. `diff OLD_ID` compares one with the active revision.
- `check saved.json --revision ID` checks a specific version without switching.
- `checkout ID` switches the active revision and keeps subsequent versions.

Each import commits the new files and the revision switch together. Each revision has its own FTS5 table so later edits don't change earlier BM25 scores.

## Search across languages

With Ollama running and `bge-m3` installed, try a Chinese query against the English files from v2.

```sh
source-window embed
source-window search "退款到原支付方式需要多久？" --ranking dense
source-window search "退款到原支付方式需要多久？" --ranking hybrid
```

Both commands print rankings. Omit `--ranking` when saving citations for `check`. On [12 test questions](evaluation/README.md), the correct passage ranked first 11 times with BGE-M3, 10 with hybrid search and 8 with FTS5. [Browse the individual results](https://sensmon3.github.io/source-window/#results).

By default `ask` selects a line by word overlap. To have a model choose from up to 12 lines, point it at a Chat Completions endpoint with JSON Schema support. This example uses [Model Ferry](https://github.com/SenSMon3/model-ferry).

```sh
source-window ask "How long do refunds take?" --embed-model bge-m3 --chat-url http://127.0.0.1:8311/v1 --model local-chat
```

The provider receives the question and candidate lines. Only send text you can share with that provider. Set `SOURCE_WINDOW_TOKEN` for bearer authentication. The model selects a label or abstains. Source Window reads the quote from SQLite. A model can still pick the wrong line.

## Storage and HTTP access

Imports accept UTF-8 `.md` and `.txt` files up to 2 MB each and 32 MB in total. The importer skips hidden paths and symlinks, normalizes line endings and splits Markdown at ATX headings and blank lines. `ask` skips lines over 480 characters. Citation checks keep the full text.

Identical text and embeddings are reused across revisions. Vector search scans the cached embeddings in memory.

Index a folder before starting the read-only API. It has no authentication, so keep it on loopback.

```sh
python -m pip install -e ".[server,dev]"
python -m pytest -q
python -m uvicorn source_window.api:factory --factory --host 127.0.0.1 --port 8314
```

[Development setup](CONTRIBUTING.md) · [Offline demo](docs/index.html) (refresh with `python -m evaluation.demo`)

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md) applies to the original code. Commercial use outside its terms requires separate permission. See [NOTICE](NOTICE) for scope and attribution.
