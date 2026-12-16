
- Observation (v1: 200-word chunks, MiniLM, top-3): "Which company developed BERT?" retrieved 3 BERT chunks but not the intro chunk containing the answer (scores 0.46-0.52). Ideas to test: smaller chunks, hybrid BM25 + vectors, reranking.
