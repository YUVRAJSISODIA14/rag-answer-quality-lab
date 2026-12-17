import json
import sys
import numpy as np
from sentence_transformers import SentenceTransformer

TOP_K = 3

with open("data/chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)
embeddings = np.load("data/embeddings.npy")
assert len(chunks) == len(embeddings), "chunks.json and embeddings.npy are out of sync - rerun src/index.py"
model = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve(question, k=TOP_K):
    q = model.encode([question], normalize_embeddings=True)[0]
    scores = embeddings @ q            # dot product = cosine similarity here
    best = np.argsort(scores)[::-1][:k]
    return [(float(scores[i]), chunks[i]) for i in best]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Who developed BERT?"
    for score, chunk in retrieve(question):
        print(f"\n[{score:.3f}] {chunk['id']}")
        print(chunk["text"][:300], "...")