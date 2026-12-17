# RAG Answer Quality Lab

A RAG pipeline with an evaluation harness that measures retrieval and generation quality separately.

## Layout
- `data/`  source documents and eval question set
- `src/`   indexing, retrieval, generation code
- `eval/`  evaluation scripts and results
- `docs/`  design notes and decisions

## Setup
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt

## Run
(TODO)

## Results (retrieval, 19 answerable questions)

| Run | Articles | Chunks | File hit | All-files | Coverage |
|---|---|---|---|---|---|
| v1: 200-word chunks | 19 | 374 | 0.95 | 0.84 | 0.77 |
| v2: 100-word chunks | 19 | 745 | 0.95 | 0.84 | 0.77 |
| v3: 100-word chunks, bigger corpus | 29 | 1047 | 0.95 | 0.84 | 0.77 |

Halving the chunk size made no meaningful difference. Full experiment log and failure cases are in [docs/notes.md](docs/notes.md).

## AI usage
See [AI_USAGE.md](AI_USAGE.md).
