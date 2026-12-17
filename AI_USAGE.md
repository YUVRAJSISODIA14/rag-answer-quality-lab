# AI Usage

I used AI tools while building this project. This log records what each tool was used for and what it wrote.
I reviewed, ran, and understood everything I kept.

## Tools
- Claude (Anthropic): concept explanations, scaffolding

## Log
| Date | Tool | What I asked | What it produced | What I did with it |
|---|---|---|---|---|
| 2026-12-15 | Claude | Explained the indexing, retrieval and generation stages of RAG | Written explanations plus small illustrative code snippets | Used for my own understanding; not copied into the repo |
| 2026-12-15 | Claude | Repo layout and starter files | Folder structure, starter README, requirements.txt, AI_USAGE template | Used as a starting point, edited to fit my project |
| 2026-12-16 | Claude | Wikipedia download script | src/download_corpus.py, plus a retry fix after Wikipedia rate-limited me | Ran it, downloaded 19 articles, checked the files |
| 2026-12-16 | Claude | Eval question drafts | Question file format and draft questions 1-21, including unanswerable ones | Checked each reference answer against the corpus text, searched the files to confirm the unanswerable ones |
| 2026-12-17 | Claude | Chunking, indexing and retrieval scripts | src/chunk.py, src/index.py, src/retrieve.py | Ran each one, got 374 chunks and a (374, 384) embeddings array, tested retrieval on a question |
| 2026-12-17 | Claude | Retrieval evaluation script and experiment log | eval/retrieval_eval.py and the structure of docs/notes.md | Ran the evaluation, recorded the numbers myself, inspected the failing questions by hand |
## Rule for myself
Add a row every time I paste in or adapt AI-written code or text. Note anything I changed or rejected.
