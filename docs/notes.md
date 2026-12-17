
- Observation (v1: 200-word chunks, MiniLM, top-3): "Which company developed BERT?" retrieved 3 BERT chunks but not the intro chunk containing the answer (scores 0.46-0.52). Ideas to test: smaller chunks, hybrid BM25 + vectors, reranking.
- Q12 failure: "BERT" appears twice in the question, so retrieval returned only BERT-article chunks; the answer is in word_embedding (Sentence embeddings section).
- Q16: top chunk was the BM25 variants chunk; the chunk with k1/b values (likely okapi_bm25_1, near the garbled formula) was not in the top 3.
- Experiment 1: chunk size 200/40 -> 100/20 (results below).
