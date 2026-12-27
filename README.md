# Source Window

Source Window is a CLI for checking whether a quote still appears in a Markdown or text file after an edit.

```diff
- Refunds reach the original payment method within ten business days.
+ Refunds reach the original payment method within three business days.
```

That's line 4 of `returns.md` in [v1](examples/v1/returns.md#L4) and [v2](examples/v2/returns.md#L4). A link to the file still works. `source-window check` reports `changed` because the original quote is gone.

[Check a refund quote](https://sensmon3.github.io/demos/refund/?lang=en) · [Six examples](https://sensmon3.github.io/source-window/) · [Search results](https://sensmon3.github.io/source-window/#results) · [简体中文](README.zh-CN.md)

## Recheck a saved search

You'll need Python 3.11+ and SQLite with FTS5. Run this from the checkout. The default search needs no model or API key.

```sh
python -m pip install .
source-window index examples/v1
source-window search "refunds" --limit 1 > saved.json
source-window index examples/v2
source-window check saved.json
source-window ask "How long do refunds take?"
```

`saved.json` contains the citation from v1. The last command reads the current revision from SQLite and quotes the updated policy.

> Refunds reach the original payment method within three business days.

| `check` result | What matched |
| --- | --- |
| `unchanged` | Same path, lines and text. |
| `moved` | One exact match at a different location in the same file. |
| `renamed` | The old path disappeared and one other file has identical contents. |
| `ambiguous` | More than one possible destination. |
| `changed` | The file still exists, but the quote is gone. |
| `removed` | The old path disappeared and no identical file remains. |
| `invalid` | The citation didn't match the revision it claimed to quote. |

Check the surrounding heading before accepting a match. A sentence moved from “Returns” to “Preorders” may mean something different.

## Work with older revisions

By default, `source-window` creates `library.sqlite` in the current directory. Keep it outside the source folder. Use `--db PATH` before the subcommand to select another database.

- `history` lists revision IDs.
- `diff OLD_ID` shows which files changed.
- `checkout ID` switches the active revision and keeps the later ones.

An import writes all files and switches the active revision in one transaction. Each revision has its own FTS5 table so new edits leave earlier BM25 scores intact.

## Search in another language

Start Ollama with `bge-m3` installed. These queries use the English v2 handbook from the first example.

```sh
source-window embed
source-window search "退款到原支付方式需要多久？" --ranking dense
source-window search "退款到原支付方式需要多久？" --ranking hybrid
```

The `--ranking` options above print a ranking trace. To produce a file you can pass to `check`, omit `--ranking`.

Across [12 check questions](evaluation/README.md), the target passage ranked first 11 times with BGE-M3, 10 with hybrid search and 8 with FTS5. [Inspect all 36 searches](https://sensmon3.github.io/source-window/#results), including the development set.

### Select a line with a model

`ask` normally picks a line by word overlap. You can point it at a Chat Completions endpoint that supports JSON Schema. This example uses [Model Ferry](https://github.com/SenSMon3/model-ferry) and its `local-chat` route.

```sh
source-window ask "How long do refunds take?" --embed-model bge-m3 --chat-url http://127.0.0.1:8311/v1 --model local-chat
```

The model gets your question and up to 12 candidate lines. It can pick a label or abstain. Source Window fetches the actual text from SQLite, so the quote is exact even when the model picks an irrelevant line. Send private text only to trusted endpoints. Set `SOURCE_WINDOW_TOKEN` if the chat service requires a bearer key.

## Storage limits

Imports read UTF-8 `.md` and `.txt` files up to 2 MB each and 32 MB per collection. Hidden paths and symlinks are skipped. Line endings are normalized. The Markdown parser recognizes ATX headings and paragraphs separated by blank lines. It keeps long lines for citation checks, but `ask` skips lines over 480 characters.

Unchanged text and embeddings are reused. The vector cache key includes the model digest and the passage with its headings. Search scans vectors in memory. This works well for small handbooks. Keeping more revisions takes more disk space.

## HTTP service and tests

Index a directory first. The server opens the database read-only and has no authentication. Bind it to loopback.

```sh
python -m pip install -e ".[server,dev]"
python -m pytest -q
python -m evaluation.demo
python -m uvicorn source_window.api:factory --factory --host 127.0.0.1 --port 8314
```

[API examples](API.md) cover pinned queries, model settings and citation checks. `evaluation.demo` updates the [offline demo](docs/index.html). See [CONTRIBUTING.md](CONTRIBUTING.md) for a smaller test run.

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md) applies to the original code. Commercial use outside its terms requires separate permission. See [NOTICE](NOTICE) for scope and attribution.
