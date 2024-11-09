# What the numbers count

Each question has a file and a line number in [v2](../examples/v2). A hit must include that line in the right file. A nearby paragraph in the same file gets no credit. The score measures retrieval, before line selection.

| Set | Ranking | First hit at 1 | Hit within 5 | MRR@5 |
| --- | --- | ---: | ---: | ---: |
| Development | SQLite FTS5 | 10/24 | 11/24 | 0.4375 |
| Development | BGE-M3 | 23/24 | 24/24 | 0.9792 |
| Development | Hybrid | 23/24 | 24/24 | 0.9792 |
| Check | SQLite FTS5 | 8/12 | 9/12 | 0.7083 |
| Check | BGE-M3 | 11/12 | 12/12 | 0.9444 |
| Check | Hybrid | 10/12 | 12/12 | 0.9028 |

I used the first 24 questions to adjust keyword filtering and fusion. The 12 check questions use the same documents and were run after that change. These are small hand-written examples. Both sets include paraphrases and questions in a different language from the answer.

On check question 11, the vector search finds the billing address on its first try. Adding the keyword ranking pushes a different invoice passage ahead of it. For this collection I'd use dense retrieval alone when I can keep the model loaded.

## Run from the repository root

```sh
python -m evaluation.run
python -m evaluation.run --model bge-m3 --set cases --output run-cases.json
python -m evaluation.run --model bge-m3 --set check --output run-check.json
```

The first command only needs SQLite and the installed package. The other two use an Ollama server on loopback with `bge-m3` already installed. For a persistent cache, pass `--db evaluation.sqlite`. Use a separate database since each run selects the sample collection.

The recorded [development run](result-cases.json) and [check run](result-check.json) include the model digest. A null rank is a miss in the top five. MRR@5 averages 1/rank over all questions with zero for a miss. Each query vector is computed once and shared by the dense and hybrid rankers. Dense search uses a cosine floor of 0.4.
