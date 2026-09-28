# Source Window

A CLI for checking citations after the source files change. Index Markdown or plain text in SQLite and keep the revision, path and lines behind each quote.

[简体中文](README.zh-CN.md) · [Compare six edits](https://sensmon3.github.io/source-window/) · [Inspect 36 searches](https://sensmon3.github.io/source-window/#results)

## Same file, same line, different refund policy

```diff
- Refunds reach the original payment method within ten business days.
+ Refunds reach the original payment method within three business days.
```

Both sentences are on line 4 of `returns.md`. Save a search against the [old handbook](examples/v1/returns.md#L4), then check it against the [new one](examples/v2/returns.md#L4).

Run from the checkout with Python 3.11+ and SQLite FTS5. No model or API key needed.

```sh
python -m pip install .
source-window index examples/v1
source-window search "refunds" --limit 1 > saved.json
source-window index examples/v2
source-window check saved.json
source-window ask "How long do refunds take?"
```

The check reports `changed`. The last command reads `returns.md`, line 4 in v2.

> Refunds reach the original payment method within three business days.

The CLI uses `library.sqlite` in the working directory. Put `--db PATH` before the command to choose another file. `history` lists content IDs. `diff OLD_ID` lists file changes. `checkout ID` moves the active pointer without deleting later revisions.

| Check | Meaning |
| --- | --- |
| unchanged | Same text at the same file and lines. |
| moved | One exact match elsewhere in the file. |
| renamed | The old path is gone. One other file has the exact original contents. |
| ambiguous | More than one possible destination. |
| changed | The path exists but the exact quote is gone. |
| removed | The path disappeared and there is no identical file. |
| invalid | The supplied quote does not match its original source. |

## Search across languages

With Ollama running locally and `bge-m3` installed, use the v2 collection from above.

```sh
source-window embed
source-window search "退款到原支付方式需要多久？" --ranking dense
source-window search "退款到原支付方式需要多久？" --ranking hybrid
```

The default search returns citations that `check` can read. Either `--ranking` option returns a diagnostic trace instead. On the 12 [check questions](evaluation/README.md), dense search put the target passage first 11 times, hybrid 10 and FTS5 8.

`ask` normally picks a line by word overlap. To let a local model pick a line, pass a Chat Completions base URL that supports JSON Schema. This example uses [Model Ferry](https://github.com/SenSMon3/model-ferry) with a `local-chat` route.

```sh
source-window ask "How long do refunds take?" --embed-model bge-m3 --chat-url http://127.0.0.1:8311/v1 --model local-chat
```

The model receives the question and up to 12 candidate lines. It can select one label or abstain. The program reads the displayed quote from SQLite. A valid quote can still be irrelevant. Use trusted endpoints for private text. Set `SOURCE_WINDOW_TOKEN` only if the configured chat provider requires a bearer key.

## What gets stored

Each import reads UTF-8 `.md` and `.txt` files, skips hidden paths and symlinks, and normalizes line endings. Limits are 2 MB per file and 32 MB per collection. Keep the database outside the source folder. A write transaction publishes all files and the active pointer together.

Every revision has its own FTS5 table so later edits cannot change old BM25 scores. Unchanged body text and embeddings are reused. Vectors are keyed by model digest and passage text including headings. Search scans vectors in memory. This is practical for a handbook. Keeping many revisions costs disk space.

Markdown handling covers ATX headings and blank-line paragraphs. Long lines stay intact for citation checks. The answer picker skips lines over 480 characters. An identical line under a different heading can mean something new, so review the context before approving an edit.

## API and tests

```sh
python -m pip install -e ".[server,dev]"
python -m pytest -q
python -m evaluation.demo
python -m uvicorn source_window.api:factory --factory --host 127.0.0.1 --port 8314
```

Index a folder first. The HTTP service opens the existing database read-only. It has no authentication. Keep it on loopback. The [API examples](API.md) cover model settings, pinned queries and checks. `evaluation.demo` refreshes the offline data in [docs](docs/index.html).

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md) applies to the original code. Commercial use outside its terms requires separate permission. See [NOTICE](NOTICE) for scope and attribution.
