"""One-command RAG pipeline.

Usage (from anywhere):
    python src/pipeline.py "Which company developed BERT?"
    python src/pipeline.py --hybrid "What does BM25 stand for?"

Builds the corpus, chunks and embeddings first if they are missing.
"""
import glob
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)   # the other scripts use paths relative to the repo root


def ensure_data():
    steps = [
        (lambda: glob.glob("data/*.txt"), "download_corpus.py"),
        (lambda: os.path.exists("data/chunks.json"), "chunk.py"),
        (lambda: os.path.exists("data/embeddings.npy"), "index.py"),
    ]
    for exists, script in steps:
        if not exists():
            print(f"Missing data - running src/{script} ...")
            subprocess.run([sys.executable, str(ROOT / "src" / script)], check=True)


def main():
    args = sys.argv[1:]
    use_hybrid = "--hybrid" in args
    question = " ".join(a for a in args if a != "--hybrid") or "Which company developed BERT?"

    ensure_data()

    # imported after ensure_data(), because retrieve.py loads the data on import
    import generate

    if use_hybrid:
        from hybrid import hybrid_retrieve as search
    else:
        from retrieve import retrieve as search

    results = search(question, generate.K)
    context = "\n\n".join(
        f"[{i + 1}] ({chunk['source']}) {chunk['text']}"
        for i, (score, chunk) in enumerate(results)
    )
    prompt = generate.TEMPLATE.format(context=context, question=question)

    text = None
    for attempt in range(2):
        try:
            resp = generate.client.models.generate_content(
                model=generate.MODEL,
                contents=prompt,
                config=generate.types.GenerateContentConfig(temperature=0.0),
            )
            text = resp.text
            break
        except Exception as e:
            print(f"API error ({e}); retrying...")
            time.sleep(15)

    mode = "hybrid" if use_hybrid else "vector"
    print(f"\nQUESTION: {question}")
    print(f"\nANSWER ({generate.MODEL}, {mode} retrieval, k={generate.K}):\n{text or 'FAILED'}")
    print("\nSOURCES:")
    for i, (score, chunk) in enumerate(results):
        print(f"[{i + 1}] {chunk['id']} (score {score:.4f})")


if __name__ == "__main__":
    main()