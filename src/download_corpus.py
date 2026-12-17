import pathlib
import re
import time
import requests

API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "rag-answer-quality-lab/0.1 (student project; contact: yuvraj student)"}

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
    "Vector space model",
    "Inverted index",
    "Latent semantic analysis",
    "Generative pre-trained transformer",
    "Named-entity recognition",
    "Hallucination (artificial intelligence)",
    "Text mining",
    "Semantic search",
    "Word-sense disambiguation",
    "Fine-tuning (deep learning)",
    "Seq2seq",
]

out = pathlib.Path("data")
out.mkdir(exist_ok=True)


def fetch(title):
    """Ask Wikipedia for one article. Retry a few times if it says slow down."""
    for attempt in range(5):
        r = requests.get(API, headers=HEADERS, timeout=30, params={
            "action": "query", "format": "json", "prop": "extracts",
            "explaintext": 1, "redirects": 1, "titles": title,
        })
        if r.status_code == 200:
            try:
                return r.json()
            except ValueError:
                pass
        wait = 3 * (attempt + 1)
        print(f"  got status {r.status_code}, waiting {wait}s and retrying...")
        time.sleep(wait)
    return None


for title in TITLES:
    data = fetch(title)
    if data is None:
        print("FAILED after retries:", title)
        continue
    page = next(iter(data["query"]["pages"].values()))
    text = page.get("extract", "")
    if not text:
        print("NOT FOUND:", title)
        continue
    text = re.split(r"\n=+ (?:See also|References|External links|Further reading|Notes) =+\n", text)[0]
    name = re.sub(r"[^a-z0-9]+", "_", page["title"].lower()).strip("_")
    path = out / f"{name}.txt"
    path.write_text(text.strip(), encoding="utf-8")
    print("saved", name)
    time.sleep(1)
