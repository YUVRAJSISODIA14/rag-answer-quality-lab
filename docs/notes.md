\# Notes



\## Setup

\- Corpus: 29 English Wikipedia articles (NLP / retrieval), downloaded 17 Dec 2026 ("Inverted index" failed to download and was skipped)

\- Eval set:22 questions (19 answerable, 2 unanswerable, 1 ambiguous), written from corpus text

\- Chunking: 100 words, 20 overlap (1,047 chunks)

\- Embeddings: all-MiniLM-L6-v2 (384 dims), cosine similarity via normalized dot product

\- Retrieval: plain vector search (numpy), top-k = 3 in the retrieval eval

\- Generation: gemini-3.8-flash, k = 10 chunks, temperature 0, strict entity-check prompt



\## Metrics

\- File hit rate: a correct source file is in the top-k

\- All-files hit rate: every needed file is in the top-k (comparison questions)

\- Answer coverage: share of the reference answer's keywords found in retrieved text (rough proxy)

\- Generation outcomes: correct, wrong refusal, correct refusal, hallucination; keyword labels were reviewed by hand



\## Retrieval experiments (19 answerable questions, top-3)



| Run | Articles | Chunks | File hit | All-files | Coverage | Coverage >= 0.6 |

|---|---|---|---|---|---|---|

| v1: 200 words, 40 overlap | 19 | 374 | 0.95 | 0.84 | 0.77 | 0.74 |

| v2: 100 words, 20 overlap | 19 | 745 | 0.95 | 0.84 | 0.77 | 0.79 |

| v3: 100 words, 20 overlap, bigger corpus | 29 | 1047 | 0.95 | 0.84 | 0.77 | 0.79 |

| v4: v3 + hybrid search (BM25 + vectors, RRF) | 29 | 1047 | 0.95 | 0.84 | 0.82 | n/a |



\### Experiment 1: chunk size 200 -> 100 words

\- Hypothesis: smaller chunks give more focused vectors, so specific facts match better.

\- Result: no meaningful change. Only coverage >= 0.6 moved, by one question (14 -> 15 of 19).

\- Caveat: with k=3 the smaller chunks supply about half as much text, so the comparison is not fully fair. Possible follow-up: 100-word chunks with k=6.



\### Experiment 2: corpus 19 -> 29 articles

\- Result: no metric changed. The extra articles did not displace the right chunks in the top 3.

\- Caveat: all 21 eval questions come from the original 19 articles, so this does not show that the new articles are retrieved correctly.

\- Check: chunks.json and embeddings.npy sizes matched (1047), so the result is not a stale-embeddings artefact.



\## Generation experiments



\### Experiment 3: k=5 vs k=10 (3 test questions)

\- k=5: "Which company developed BERT?" was refused, because the answering chunk (bert\_language\_model\_23) was at retrieval rank 8. The refusal was correct for the context supplied.

\- k=10: that question was answered correctly, but "BERT-LARGE training cost" was answered "500 USD", which is the BERT-BASE figure (wrong-entity answer).



\### Experiment 4: strict entity-check prompt

\- gemini-3.5-flash-lite refused all three test questions, including the Google question whose answering chunk was in the context (over-refusal).

\- gemini-3.8-flash answered all three correctly (Google; "I don't know" for the BERT-LARGE cost; "I don't know" for the word2vec language).

\- Model strength mattered more than prompt wording. Only 3 questions tested at this stage.

\- An earlier run hit a syntax error in the prompt template; the result held after the template was replaced with a clean copy.

* Experiment 5: hybrid search (BM25 via rank-bm25 + vectors, reciprocal rank fusion, k=3, same chunks and corpus as v3). File hit 0.95 and all-files 0.84 unchanged; coverage 0.77 -> 0.82 (about one question's worth, so not conclusive). Q16 (BM25 parameters) improved to 0.75 coverage (it was 0.33 in the first 200-word run, so not a controlled comparison). Q12 (Sentence-BERT) still a file miss: the answering chunk ranked 29 by vectors, 4 by BM25 and 14 after fusion, with BERT-article chunks filling the top slots. Two-article questions Q15 and Q19 scored slightly lower (0.50, 0.32). Hybrid search helps with exact terms but does not solve the multi-article or repeated-term cases. Results in eval/results\_hybrid.json.

Q22 (ambiguous: "How does attention work?"), added after the main run (1 extra request): the answer correctly explained the machine-learning meaning (weights for relative importance; direct access to any token) but did not mention other readings (e.g. human selective attention, seq2seq vs self-attention) or ask for clarification. Judged by hand as partial: right content, silent on the ambiguity. The prompt has no instruction about ambiguous questions; adding one ("if the question has several readings, say so") is a candidate fix, untested because of the API quota.

\### Generation eval v1 (gemini-3.8-flash, k=10, strict prompt, 21 questions)

\- Script labels: 15 correct, 2 check-by-hand, 2 wrong refusals, 2 correct refusals, 0 hallucinations.

\- After hand review: 17/19 answerable correct (Q11 and Q19 were flagged by the keyword check but are correct), 2 wrong refusals (Q12, Q15), 2/2 unanswerable correctly refused, 0 hallucinations.

\- Both unanswerable questions were refused, including BERT-LARGE cost, which the looser prompt had answered with the BERT-BASE figure.

\- Results are saved in eval/results\_generation\_v1.json.



\### Wrong-refusal diagnosis (no API calls)

\- Q12 (Sentence-BERT): no top-10 chunk contains "Sentence-BERT" or "siamese"; the BERT article filled all slots. Retrieval failure.

\- Q15 (BM25 vs word embeddings): both needed chunks were in the top 10 (okapi\_bm25\_1 at rank 4, word\_embedding\_0 at rank 6), but the model refused. Generation (prompt) failure.

\- Q15 prompt test (single question, saved results unchanged): adding "For comparison questions, combine the relevant facts from different context passages" turned the refusal into a correct comparison answer. Only one question was tested; the effect on the others is unknown.



\### Experiment 5: hybrid search (BM25 + vectors, reciprocal rank fusion, k=3)

\- File hit 0.95 and all-files 0.84 unchanged; coverage 0.77 -> 0.82 (about one question's worth, so not conclusive).

\- Q16 (BM25 parameters) improved to 0.75 coverage (it was 0.33 in the first 200-word run, so not a controlled comparison).

\- Q12 (Sentence-BERT) is still a file miss: the answering chunk ranked 29 by vectors, 4 by BM25 and 14 after fusion, with BERT-article chunks filling the top slots.

\- Two-article questions Q15 and Q19 scored slightly lower (0.50, 0.32).

\- Hybrid search helps with exact terms but does not solve the multi-article or repeated-term cases. Results in eval/results\_hybrid.json.



\## Failure cases (retrieval, v1)

\- Q12 (Sentence-BERT): all top-3 chunks came from the BERT article because "BERT" appears twice in the question; the answer is in word\_embedding (Sentence embeddings section). Only complete file miss.

\- Q16 (BM25 parameters): top chunk was the BM25 variants chunk; the chunk with k1 and b values was not retrieved. Possible cause: garbled formula text from the Wikipedia download adds noise.

\- Q2: lower coverage, probably only part of the needed text was retrieved.

\- "Which company developed BERT?": the intro chunk ranked 23 of 1047 (score 0.359); retrieved scores for BERT chunks were flat (0.44-0.49).



\## Observations

\- Wikipedia math formulas come out garbled in the plain-text download and add noise to chunks. Possible fix: strip formula lines before indexing.

\- The embedding model reads about 256 tokens, so the ends of 200-word chunks may be ignored.

\- The eval set is small (19 answerable questions), so one question moves a metric by about 0.05. Small differences are not evidence.

\- A pipeline can fail silently. Printing the final prompt is a cheap debugging aid.



\## Constraints

\- gemini-3.8-flash free tier allows 5 requests/minute and 20 requests/day (AI Studio rate-limit page, Dec 2026). A full 21-question generation run cannot finish in one day. The eval script saves after each question and resumes.



\## Ideas to test next

1\. Hybrid search (BM25 + vectors), aimed at Q12 and Q16

2\. 100-word chunks with k=6

3\. Strip garbled formula lines before chunking

4\. Reranking: retrieve the top 20 chunks, then re-rank them with a cross-encoder

5\. Add a comparison-question sentence to the prompt, then rerun all 21 questions as v2

6\. Prompt instruction to acknowledge ambiguous questions.

