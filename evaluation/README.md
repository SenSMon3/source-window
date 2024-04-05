# Check a search result

Each question points to a line in [v2](../examples/v2). A hit has to include that
line in the right file. A nearby paragraph gets no credit. A null rank means a
miss in the first five results. MRR@5 averages the reciprocal rank, with zero
for a miss.

From the repository root, run the 24 development questions and the 12 check
questions against SQLite FTS5.

```sh
python -m evaluation.run --set cases --output run-cases.json
python -m evaluation.run --set check --output run-check.json
```

To compare vector and hybrid search, add `--model MODEL_ID` to each command. Use the
ID reported by `GET http://127.0.0.1:8000/v1/models` on your local server. Set `--base URL` if you use another
endpoint. The server needs to accept an array of strings at `POST /v1/embeddings` and
return one indexed embedding per string. Use inputs that fit the model's
context window. The client rejects reported truncation but cannot detect
a server that silently drops text.

The cache key includes the server URL, model ID and reported digest, revision
or version. If the server supplies only a model name, pass `--model-version VERSION` with a
stable identifier for the installed weights. Change it when the weights
change. To reuse the index, add `--db evaluation.sqlite` and keep that database separate
from your usual collection.
