import sys
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from retrieve import retrieve

load_dotenv()

MODEL = "gemini-3.8-flash"    # fallback: "gemini-3.8-flash"
K = 10                             # chunks passed to the model
client = genai.Client()

TEMPLATE = """You are a careful assistant. Answer the question using ONLY the context below.
If the context does not contain the answer, reply exactly: I don't know based on the provided documents.
Check that the context is about the same entity the question asks about. A statement that people at an organization created something answers a question about which company or organization created it. But if the context gives a figure or fact for a different model, version or entity than the one asked about (for example a cost for BERT-BASE when the question asks about BERT-LARGE), that does not answer the question, so reply: I don't know based on the provided documents.
Cite the sources you used like [1], [2]. Keep the answer short.

Context:
{context}

Question: {question}
Answer:"""


def answer(question, k=K):
    results = retrieve(question, k)
    context = "\n\n".join(
        f"[{i + 1}] ({chunk['source']}) {chunk['text']}"
        for i, (score, chunk) in enumerate(results)
    )
    prompt = TEMPLATE.format(context=context, question=question)

    for attempt in range(2):
        try:
            resp = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.0),
            )
            return resp.text, results
        except Exception as e:
            print(f"  API error ({e}); waiting and retrying...")
            time.sleep(10 * (attempt + 1))
    return None, results


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Which company developed BERT?"
    text, results = answer(question)
    print("\nANSWER:\n" + (text or "FAILED after retries"))
    print("\nSOURCES:")
    for i, (score, chunk) in enumerate(results):
        print(f"[{i + 1}] {chunk['id']} (score {score:.3f})")
