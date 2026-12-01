# Reproduce a citation change

Use Python 3.11+ with SQLite FTS5. Start in a clean virtual environment.

~~~sh
python -m pip install ".[server,dev]"
python -m pytest -q tests/test_concurrent_publish.py tests/test_cite.py
python -m pytest -q
python -m evaluation.demo
git diff -- docs/records.js
~~~

For a wrong quote, attach two small Markdown revisions with invented text.
Give the query, original line range, expected quote and observed check result.
Keep the heading if it changes the meaning of a repeated sentence.

For a write conflict, include the SQLite version, whether the database was
new and how many writers opened it together. Use a temporary file in tests.
Verify each returned revision with a separate reader after all writers finish.

The last two commands check the browser data against the [evaluation
fixtures](evaluation/README.md). Review changes to those records alongside
the source revisions.
