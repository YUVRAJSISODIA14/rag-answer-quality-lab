# Notes

## Setup

* \- Corpus: 29 English Wikipedia articles (NLP / retrieval), downloaded 17 Dec 2026 ("Inverted index" failed to download and was skipped)
* Eval set: 21 questions (19 answerable, 2 unanswerable), written from corpus text
* Embeddings: all-MiniLM-L6-v2 (384 dims), cosine similarity via normalized dot product
* Retrieval:Generation: gemini-3.8-flash, k=10 chunks, temperature 0, strict entity-check prompt.

## Metrics (eval/retrieval\_eval.py)

\- File hit rate: a correct source file is in the top-k

* All-files hit rate: every needed file is in the top-k (comparison questions)
* Answer coverage: share of the reference answer's keywords found in retrieved text (rough proxy)
* Unanswerable questions are skipped here and will be tested at the generation stage

## Experiments

|Run|Chunks|File hit|All-files|Coverage|Coverage >= 0.6|
|-|-|-|-|-|-|
|v1: 200 words, 40 overlap|374|0.95|0.84|0.77|0.74|
|v2: 100 words, 20 overlap|745|0.95|0.84|0.77|0.79|
|v3: 100 words, 20 overlap, 29 articles|1047|0.95|0.84|0.77|0.79|

###### 

###### \### Experiment 1: chunk size 200 -> 100 words

###### \- Hypothesis: smaller chunks give more focused vectors, so specific facts match better.

###### \- Result: no meaningful change. Only coverage >= 0.6 moved, by one question (14 -> 15 of 19).

###### \- Caveat: with k=3 the smaller chunks supply about half as much text, so the comparison is not fully fair. Possible follow-up: 100-word chunks with k=6.

###### 

###### \### Experiment 2: corpus 19 -> 29 articles

###### \- Result: no metric changed. The extra articles did not displace the right chunks in the top 3.

###### \- Caveat: all 21 eval questions come from the original 19 articles, so this does not show that the new articles are retrieved correctly. Possible follow-up: add questions about the new articles.

###### \- Check: chunks.json and embeddings.npy sizes matched (1047), so the result is not a stale-embeddings artefact.
- Experiment 4: strict entity-check prompt on gemini-3.5-flash-lite (k=10). All three test questions returned "I don't know", including "Which company developed BERT?", whose answering chunk was in the context (source 8 of 10). The strict rule made the lite model over-refuse. An earlier run had a syntax error in the prompt template, but the result held after the template was replaced with a clean copy.

- Experiment 4 result: with the strict entity-check prompt, gemini-3.5-flash-lite refused all three test questions (over-refusal), while gemini-3.8-flash answered all three correctly (Google; "I don't know" for BERT-LARGE cost; "I don't know" for the word2vec language). Model strength mattered more than prompt wording. Caveat: only 3 questions tested; full evaluation pending.

## 

## Failure cases (v1)

\- Q12 (Sentence-BERT): all top-3 chunks came from the BERT article because "BERT" appears twice in the question; the answer is in word\_embedding (Sentence embeddings section). Only complete file miss.

* Q16 (BM25 parameters): top chunk was the BM25 variants chunk; the chunk with k1 and b values was not retrieved. Possible cause: garbled formula text from the Wikipedia download adds noise.
* Q2, Q15, Q19: lower coverage, probably only part of the needed text was retrieved.
* "Which company developed BERT?": retrieved BERT chunks but not the intro chunk containing "Google".

- Q15 prompt test (single question, no saved results changed): adding "For comparison questions, combine the relevant facts from different context passages" to the prompt turned the v1 refusal into a correct comparison answer. So the Q15 wrong refusal was caused by the prompt, not by retrieval. Only one question was tested, because of the free-tier quota (20 requests/day); the effect on the other questions is unknown.
- v1 generation results are kept in eval/results_generation_v1.json.

- Constraint: gemini-3.8-flash free tier allows 5 requests/minute and 20 requests/day (AI Studio rate-limit page, Dec 2026). A full 21-question generation eval cannot finish in one day; the eval script saves after each question and resumes.
## 

## Observations

\- Wikipedia math formulas come out garbled in the plain-text download and add noise to chunks. Possible fix: strip formula lines before indexing.

* The embedding model reads about 256 tokens, so the ends of 200-word chunks may be ignored.
* The eval set is small (19 answerable questions), so one question moves a metric by about 0.05. Small differences are not evidence.

- Generation eval v1, hand-reviewed (gemini-3.8-flash, k=10, strict entity-check prompt): 17/19 answerable correct, 2 wrong refusals (Q12 Sentence-BERT, Q15 BM25 vs word embeddings), 2/2 unanswerable correctly refused, 0 hallucinations. Q11 and Q19 were flagged by the keyword check but judged correct by hand (different wording). Both unanswerable questions were refused, including BERT-LARGE cost, which the looser prompt had answered with the BERT-BASE figure.

##Ideas to test next

1\. Hybrid search (BM25 + vectors), aimed at Q12 and Q16
2. 100-word chunks with k=6
3. Strip garbled formula lines before chunking
4. Reranking: retrieve the top 20 chunks, then re-rank them with a cross-encoder

