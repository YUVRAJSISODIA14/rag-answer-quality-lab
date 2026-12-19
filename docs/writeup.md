\# What failed and why



\*\*Project:\*\* RAG question answering over 29 Wikipedia articles on NLP and retrieval, with a retrieval and generation evaluation on 22 questions. Code and results: see README.md and docs/notes.md.



\## Setup

Articles are split into 100-word chunks (1,047 chunks), embedded with all-MiniLM-L6-v2 and searched by cosine similarity. Gemini (gemini-3.8-flash) answers from the top 10 chunks with a prompt that requires answers only from the context.



\## Results

\- Retrieval hit rate (a chunk from a correct source article is in the top 3): 0.95 on 19 answerable questions. This is a file-level measure: it does not show that the chunk containing the answer was retrieved. Chunk size (200 vs 100 words) and corpus size (19 vs 29 articles) did not change it. Hybrid search (BM25 + vectors) raised keyword coverage from 0.77 to 0.82, about one question's worth.

\- Generation: 17 of 19 answerable questions correct and both unanswerable questions correctly refused, after hand review of the script's labels.



\## What failed and why

1\. \*\*Sentence-BERT question (retrieval).\*\* The answering chunk ranked 29th by vectors, 4th by BM25 and 14th after fusion. The question contains "BERT" twice, so chunks from the BERT article took every top slot. Hybrid search helped but did not fix it.

2\. \*\*BM25 vs word embeddings (prompt).\*\* Both needed chunks were in the context, but the model refused. The strict prompt treated "no single passage states the comparison" as "no answer". One added sentence ("combine facts from different passages") produced a correct answer in a single test.

3\. \*\*BERT-LARGE training cost (faithfulness).\*\* With a looser prompt the model answered "500 USD", which is the BERT-BASE figure. A stricter "same entity" prompt fixed it on gemini-3.8-flash, but the smaller gemini-3.5-flash-lite then refused every test question. Model strength mattered more than wording.

4\. \*\*Ambiguous question.\*\* "How does attention work?" got a correct machine-learning answer that never mentioned other meanings. Judged partial by hand.

5\. \*\*Silent failures in my own tests.\*\* A generation run returned "I don't know" for all three questions when a prompt-template edit went wrong, and one evaluation counted empty API responses as outcomes. Both looked like model behaviour until I checked what the model actually received.



\## Limitations

\- Only 19 answerable questions, so one question moves a metric by about 0.05.

\- Coverage is a keyword proxy, not a correctness measure, and the generation labels needed manual review.

\- Faithfulness was not measured claim by claim. Unanswerable-question behaviour and the BERT-LARGE case are the evidence I have.

\- The free Gemini tier (5 requests a minute, 20 a day) prevented repeated full generation runs, so prompt changes were tested on single questions.



\## Next steps

Reranking with a cross-encoder, RAGAS faithfulness and context precision/recall, a larger eval set including the 10 added articles, and a prompt instruction for ambiguous questions.

