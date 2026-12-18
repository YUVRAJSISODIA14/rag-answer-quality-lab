import json
import os
import re
import sys
import time

sys.path.insert(0, "src")
import generate
from generate import answer

STOP = {"that", "this", "with", "from", "have", "their", "which", "than",
        "they", "were", "been", "into", "also", "such", "only", "does"}
OUT = "eval/results_generation.json"

with open("data/eval_questions.json", encoding="utf-8") as f:
    questions = json.load(f)


def keywords(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if (len(w) >= 4 or w.isdigit()) and w not in STOP}


def is_refusal(text):
    t = text.lower().replace("’", "'")
    return "i don't know" in t or "i do not know" in t


# Resume: keep earlier answers from the same model and k that are not empty
done = {}
if os.path.exists(OUT):
    old = json.load(open(OUT, encoding="utf-8"))
    if old.get("model") == generate.MODEL and old.get("k") == generate.K:
        done = {r["id"]: r["answer"] for r in old["rows"] if r["answer"].strip()}

rows = []
for q in questions:
    if q["id"] in done:
        text = done[q["id"]]
    else:
        text, _ = answer(q["question"])
        text = text or ""
        time.sleep(20)   # stay inside free-tier rate limits

    if not text.strip():
        outcome, coverage = "api_failure", None
    elif q["type"] == "unanswerable":
        outcome = "correct_refusal" if is_refusal(text) else "hallucination"
        coverage = None
    else:
        kws = keywords(q["reference_answer"])
        coverage = sum(1 for w in kws if w in text.lower()) / max(len(kws), 1)
        if is_refusal(text):
            outcome = "wrong_refusal"
        elif coverage >= 0.6:
            outcome = "correct"
        else:
            outcome = "check_by_hand"

    rows.append({"id": q["id"], "type": q["type"], "outcome": outcome,
                 "coverage": None if coverage is None else round(coverage, 2),
                 "answer": text})
    print(f"Q{q['id']:>2} {q['type']:<12} {outcome:<16} {text[:70]!r}")

    with open(OUT, "w", encoding="utf-8") as f:   # save after every question
        json.dump({"model": generate.MODEL, "k": generate.K, "rows": rows}, f, indent=2)

counts = {}
for r in rows:
    counts[r["outcome"]] = counts.get(r["outcome"], 0) + 1

print(f"\n--- Generation eval (model={generate.MODEL}, k={generate.K}) ---")
for name in ["correct", "check_by_hand", "wrong_refusal", "correct_refusal", "hallucination", "api_failure"]:
    print(f"{name:<16}: {counts.get(name, 0)}")