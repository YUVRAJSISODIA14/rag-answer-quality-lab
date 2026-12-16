import pathlib
import re
import requests

API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "rag-answer-quality-lab/0.1 (student project)"}

TITLES = [
    "BERT (language model)",
    "Transformer (deep learning architecture)",
    "Word embedding",
    "Retrieval-augmented generation",
    "Natural language processing",
    "Large language model",
    "Attention (machine learning)",
    "Word2vec",
    "Recurrent neural network",
    "Long short-term memory",
    "Information retrieval",
    "Okapi BM25",
    "Tf–idf",
    "Cosine similarity",
    "Vector database",
    "Question answering",
    "Sentiment analysis",
    "Machine translation",
    "Prompt engineering",
]

out = pathlib.Path("data")
out.mkdir(exist_ok=True)

for title in TITLES:
    r = requests.get(API, headers=HEADERS, params={
        "action": "query", "format": "json", "prop": "extracts",
        "explaintext": 1, "redirects": 1, "titles": title,
    })
    page = next(iter(r.json()["query"]["pages"].values()))
    text = page.get("extract", "")
    if not text:
        print("NOT FOUND:", title)
        continue
    text = re.split(r"\n=+ (?:See also|References|External links|Further reading|Notes) =+\n", text)[0]
    name = re.sub(r"[^a-z0-9]+", "_", page["title"].lower()).strip("_")
    (out / f"{name}.txt").write_text(text.strip(), encoding="utf-8")
    print("saved", name)
