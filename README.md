# RAG Answer Quality Lab

A small retrieval-augmented generation (RAG) pipeline over Wikipedia articles, built to measure
retrieval quality and answer quality separately, and to record what fails and why.

## Layout
- `data/`  corpus (`.txt` articles), eval questions, generated chunks and embeddings
- `src/`   download, chunking, indexing, retrieval and generation code
- `eval/`  retrieval and generation evaluation scripts and results
- `docs/`  experiment log and notes (`docs/notes.md`)

## Corpus
29 English Wikipedia articles on NLP and information retrieval, downloaded 17 Dec 2026.
Text from Wikipedia, licensed CC BY-SA. Regenerate with `python src/download_corpus.py`.

## Setup
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

Create a `.env` file with your Gemini API key (never commit it):

    GEMINI_API_KEY=your-key-here

## Run
    python src/download_corpus.py     # download the articles
    python src/chunk.py               # split into chunks
    python src/index.py               # embed the chunks
    python src/retrieve.py "your question"
    python src/generate.py "your question"

## Pipeline
1. Chunking: 100-word chunks with 20-word overlap (1,047 chunks).
2. Embeddings: sentence-transformers `all-MiniLM-L6-v2`, cosine similarity.
3. Retrieval: top-k vector search (numpy).
4. Generation: Gemini (`gemini-3.8-flash`), 10 chunks as context, temperature 0,
   prompt tells the model to answer only from context and to refuse otherwise.

## Evaluation set
21 questions with a source file and reference answer: single-fact lookups, multi-article
comparisons, and 2 questions whose answers are not in the corpus.
(Still to add: an ambiguous question.)

## Results
(TODO: retrieval table, generation counts)

## Failure cases
(TODO: summarise from docs/notes.md)

## Limitations
- Small eval set (19 answerable questions), so one question moves a metric by about 0.05.
- Answer coverage is a keyword proxy, not a true correctness measure.
- Free-tier Gemini limits (5 requests/min, 20/day) prevent repeated full generation runs.

## AI usage
See [AI_USAGE.md](AI_USAGE.md).