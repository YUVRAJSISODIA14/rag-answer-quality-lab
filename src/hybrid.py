import re
import sys
import numpy as np
from rank_bm25 import BM25Okapi
from retrieve import chunks, embeddings, model


def tok(text):
    return re.findall(r"[a-z0-9]+", text.lower())


bm25 = BM25Okapi([tok(c["text"]) for c in chunks])


def hybrid_retrieve(question, k=3, pool=50, rrf_k=60):
    q = model.encode([question], normalize_embeddings=True)[0]
    vec_rank = np.argsort(embeddings @ q)[::-1][:pool]
    bm_rank = np.argsort(bm25.get_scores(tok(question)))[::-1][:pool]

    fused = {}
    for rank, i in enumerate(vec_rank):
        fused[int(i)] = fused.get(int(i), 0) + 1 / (rrf_k + rank + 1)
    for rank, i in enumerate(bm_rank):
        fused[int(i)] = fused.get(int(i), 0) + 1 / (rrf_k + rank + 1)

    best = sorted(fused, key=fused.get, reverse=True)[:k]
    return [(fused[i], chunks[i]) for i in best]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Which company developed BERT?"
    for score, chunk in hybrid_retrieve(question):
        print(f"\n[{score:.4f}] {chunk['id']}")
        print(chunk["text"][:300], "...")