import json
import re
import sys

sys.path.insert(0, "src")
from retrieve import retrieve   # loads chunks, embeddings and the model

K = 3
STOP = {"that", "this", "with", "from", "have", "their", "which", "than",
        "they", "were", "been", "into", "also", "such", "only", "does"}

with open("data/eval_questions.json", encoding="utf-8") as f:
    questions = json.load(f)


def keywords(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if (len(w) >= 4 or w.isdigit()) and w not in STOP}


rows = []
for q in questions:
    if q["type"] == "unanswerable":
        continue
    results = retrieve(q["question"], K)
    retrieved_files = {c["source"] for _, c in results}
    expected = {s.strip() for s in q["source_file"].split("+")}
    file_hit = bool(expected & retrieved_files)
    all_files = expected <= retrieved_files

    retrieved_text = " ".join(c["text"] for _, c in results).lower()
    kws = keywords(q["reference_answer"])
    coverage = sum(1 for w in kws if w in retrieved_text) / max(len(kws), 1)

    rows.append({
        "id": q["id"], "type": q["type"], "file_hit": file_hit,
        "all_files": all_files, "coverage": round(coverage, 2),
        "top_chunk": results[0][1]["id"], "top_score": round(results[0][0], 3),
    })
    print(f"Q{q['id']:>2} {q['type']:<11} file_hit={file_hit!s:<5} "
          f"coverage={coverage:.2f} top={results[0][1]['id']}")

n = len(rows)
print("\n--- Baseline (k=%d, %d answerable questions) ---" % (K, n))
print("File hit rate      :", round(sum(r["file_hit"] for r in rows) / n, 2))
print("All-files hit rate :", round(sum(r["all_files"] for r in rows) / n, 2))
print("Answer coverage    :", round(sum(r["coverage"] for r in rows) / n, 2))
print("Coverage >= 0.6    :", round(sum(r["coverage"] >= 0.6 for r in rows) / n, 2))

with open("eval/results_baseline.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=2)