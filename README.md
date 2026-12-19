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

Setup and the pipeline command were tested from a fresh clone on Windows (Python 3.14), 19 Dec 2026.

## Run
      python src/pipeline.py "your question"            # vector retrieval + Gemini answer
    python src/pipeline.py --hybrid "your question"   # hybrid (BM25 + vectors) retrieval

The first run builds the corpus, chunks and embeddings automatically if they are missing
(download_corpus.py, chunk.py, index.py). Evaluation:

    python eval/retrieval_eval.py     # retrieval metrics (no API calls)
    python eval/hybrid_eval.py        # hybrid retrieval metrics (no API calls)
    python eval/generation_eval.py    # generation outcomes (uses the Gemini API, 21 requests) 

## Pipeline
1. Chunking: 100-word chunks with 20-word overlap (1,047 chunks).
2. Embeddings: sentence-transformers `all-MiniLM-L6-v2`, cosine similarity.
3. Retrieval: top-k vector search (numpy).
4. Generation: Gemini (`gemini-3.8-flash`), 10 chunks as context, temperature 0,
   prompt tells the model to answer only from context and to refuse otherwise.

## Evaluation set
21 questions with a source file and reference answer: single-fact lookups, multi-article
comparisons, and 2 questions whose answers are not in the corpus.

Question 22 is ambiguous ("How does attention work?"); its answer is judged by hand.

## Results

One-page write-up: [docs/writeup.md](docs/writeup.md)

### Retrieval (19 answerable questions, top-3 chunks)

| Run | Articles | Chunks | File hit | All-files | Coverage |
|---|---|---|---|---|---|
| v1: 200-word chunks | 19 | 374 | 0.95 | 0.84 | 0.77 |
| v2: 100-word chunks | 19 | 745 | 0.95 | 0.84 | 0.77 |
| v3: 100-word chunks, bigger corpus | 29 | 1047 | 0.95 | 0.84 | 0.77 |
| v4: v3 + hybrid search (BM25 + vectors) | 29 | 1047 | 0.95 | 0.84 | 0.82 |

- File hit: a correct source file is in the top 3. All-files: every needed file is in the top 3.
- Coverage: share of the reference answer's keywords found in the retrieved text (a rough proxy).
- Chunk size and corpus size made no meaningful difference. Hybrid search raised coverage by 0.05, about one question's worth on 19 questions, so it is not conclusive.

### Generation (gemini-3.8-flash, 10 chunks, temperature 0, 21 questions)

Labels came from a keyword script and were then reviewed by hand.

| Outcome | Count |
|---|---|
| Answerable questions answered correctly | 17 of 19 |
| Answerable questions wrongly refused | 2 (Q12, Q15) |
| Unanswerable questions correctly refused | 2 of 2 |
| Unanswerable questions wrongly answered | 0 |

- The strict "same entity" prompt fixed a hallucination: with a looser prompt, the question about BERT-LARGE's training cost was answered with the BERT-BASE figure (500 USD).
- A smaller model (gemini-3.5-flash-lite) refused every test question under the same strict prompt, so model strength mattered more than wording.

## Failure cases

- **Q12 (Sentence-BERT): retrieval failure.** The answering chunk ranked 29th by vector search, 4th by BM25 and 14th after hybrid fusion. The question contains "BERT" twice, so chunks from the BERT article fill the top slots. Hybrid search helps but does not fix it.
- **Q15 (BM25 vs word embeddings): prompt failure.** Both needed chunks were in the 10 passed to the model, but it refused. Adding one sentence to the prompt ("combine the relevant facts from different context passages") produced a correct answer in a single-question test. The full set was not rerun, because of the API quota.
- **Q16 (BM25 parameters):** improved with hybrid search, which suits exact terms like k1 and b.
- **Wikipedia formulas:** math comes out garbled in the plain-text download and adds noise to chunks.
- **Q22 (ambiguous: "How does attention work?"):** the answer explained the machine-learning meaning correctly but did not mention other readings or ask which was meant. Judged partial by hand. The prompt has no instruction about ambiguous questions.

## What I would try next
- Reranking: retrieve about 20 chunks, then re-rank with a cross-encoder.
- Rerun all 21 generation questions with the comparison-question prompt sentence and hybrid retrieval.
- A larger eval set that includes questions about the 10 added articles and more ambiguous questions.
- Prompt instruction to acknowledge ambiguous questions.
- RAGAS metrics (faithfulness, context precision and recall) on top of the keyword-based checks.

## Limitations
- Small eval set (19 answerable questions), so one question moves a metric by about 0.05.
- Answer coverage is a keyword proxy, not a true correctness measure.
- Free-tier Gemini limits (5 requests/min, 20/day) prevent repeated full generation runs.

## AI usage
See [AI_USAGE.md](AI_USAGE.md).
