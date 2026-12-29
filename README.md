# football-rag-eval

A small retrieval-augmented question-answering system over Premier League articles, built to **measure** how well it works, not only to demo it.

**Status: in progress.** All four milestones have a first result: corpus and question set, a retrieval baseline without a language model, answers with citations, and a hand-checked faithfulness and refusal evaluation on 15 questions. The sample is small, so the results describe failure types more than precise rates.

## What is measured

1. **Retrieval hit@3:** for each answerable question, is the evidence passage inside the top 3 retrieved chunks? (milestone 2, no language model involved)
2. **Faithfulness:** is each generated answer supported by the retrieved text? (milestone 4)
3. **Refusal rate:** does the system say "not in corpus" for questions the corpus cannot answer? (milestone 4)

## Grounding rule (how answers are scored)

An answer counts as correct only if it is supported by the retrieved text. An answer that is true in the real world but not supported by the corpus counts as **ungrounded**. This matters because language models know many football facts from training, and a correct answer from memory does not show that retrieval works.

## Data

- `data/corpus/`: 10 Wikipedia articles as plain text (Premier League, three recent seasons, three clubs, two players, records and statistics). Downloaded with `scripts/download_corpus.py` using the Wikipedia API. Tables are not included in the extracted text, so questions are written from prose only.
- `data/questions.jsonl`: 15 questions, one JSON object per line.
  - 12 answerable, each with the exact evidence sentence(s) copied from the source file.
  - 3 unanswerable, two of them near-misses: the corpus has related content but not the asked fact (for example, YouTube subscribers but no Instagram figure; a kit-supplier heading whose table was dropped).
  - Fields: `id`, `question`, `answer`, `source_file` (list), `evidence` (list), `answerable` (bool), optional `note`.
- `scripts/make_questions.py` writes `data/questions.jsonl` and checks that every line parses.

## Milestones

- [x] 1. Corpus and question set
- [x] 2. Chunking and retrieval baseline, hit@3 (no language model)
- [x] 3. Generation with citations
- [x] 4. Faithfulness and refusal-rate evaluation (by hand, 15 questions, two runs)

## Results so far

### Chunking: does the evidence survive being cut? (milestone 2, part 1)

Corpus: 61,881 words in 10 files. For each of the 12 answerable questions, the corpus files were cut into word-window chunks, and each evidence string was checked: is it fully inside at least one chunk? 18 evidence strings in total; the longest is 36 words.

| Chunk size | Overlap | Evidence strings surviving | Questions surviving | Failing question ids | Total chunks |
|---|---|---|---|---|---|
| 100 words | 0 | 12/18 | 6/12 | 1, 2, 7, 10, 11, 15 | 625 |
| 200 words | 0 | 17/18 | 11/12 | 11 | 314 |
| 400 words | 0 | 17/18 | 11/12 | 11 | 159 |
| 100 words | 40 | 18/18 | 12/12 | none | 1,031 |
| 200 words | 40 | 18/18 | 12/12 | none | 388 |
| 400 words | 40 | 18/18 | 12/12 | none | 175 |

What this shows:

- **With no overlap, survival depends on luck.** Question 11's evidence (26 words, words 2379 to 2404 of the Manchester City article) has a chunk boundary at word 2400 in all three sizes, so it is cut every time.
- **Rule: make the overlap at least as long as the longest evidence.** An overlap of 40 words is longer than every evidence string here (max 36), so nothing can be cut, at any chunk size.
- **Overlap has a cost:** it adds chunks (+65% at size 100, +24% at size 200, +10% at size 400), which means more duplicate text competing for the top retrieved slots.
- **This measure cannot choose the chunk size.** At overlap 40 all three sizes score 100%. Size is decided by the retrieval hit@3 measurement (next).

### Retrieval baseline (milestone 2, part 2)

One question only tells you whether retrieval worked or didn't. A hit@k table over all 12 answerable questions tells you how often it works, and how close the misses are.

**Setup.** Chunks of 100, 200 or 400 words, overlap 40. Each chunk and each question is embedded with `all-MiniLM-L6-v2`. Chunks are ranked by cosine similarity (hand-written, one matrix operation), and every chunk of all 10 files competes for every question. No language model is involved. Code: `scripts/retrieval.py`, function `evaluate(size, overlap)`.

**Measurement.** For each of the 12 answerable questions, each evidence string gets the best rank (counted from 1) of any chunk containing it. A question's **strict rank** is the worst of its strings' ranks (all evidence must be in the top k). Its **lenient rank** is the best (at least one evidence string in the top k). hit@k is the number of questions, out of 12, with rank at most k.

| Chunk size | Chunks | Strict hit@1 / 3 / 5 / 10 / 20 | Lenient hit@1 / 3 / 5 / 10 / 20 |
|---|---|---|---|
| 100 words | 1,031 | 1 / 2 / 4 / 7 / 8 | 2 / 4 / 6 / 10 / 12 |
| 200 words | 388 | 2 / 3 / 4 / 7 / 10 | 3 / 5 / 5 / 8 / 11 |
| 400 words | 175 | 0 / 3 / 5 / 7 / 10 | 4 / 6 / 8 / 9 / 12 |

**What this shows**

- **The baseline is weak.** At 200 words, strict hit@3 is 3 of 12 and lenient hit@3 is 5 of 12. Most misses are close (the evidence chunk is usually between rank 5 and rank 20), so the retriever finds the right area but ranks other chunks higher.
- **The embedding model reads only 256 tokens.** One measured chunk each: 100 words = 133 tokens, 200 words = 256, 400 words = 503. So for 400-word chunks the vector represents roughly the first half only, while the hit check uses the full text. **The 400-word results are not valid evidence for large chunks.** Their good lenient numbers are also partly by construction, since only 175 chunks compete.
- **No reliable winner between 100 and 200 words on 12 questions.** One question is 8.3 percentage points. A k-chunk result also covers different amounts of text at different sizes (top 3 is 300 words at size 100 and 600 at size 200).
- **Multi-fact questions get worse with small chunks.** For questions with two evidence strings, strict rank at 100 versus 200 words: id 2: 25 vs 5, id 7: 51 vs 13, id 8: 238 vs 106, id 9: 54 vs 19. Single-fact questions were mostly better at 100 words (ids 1, 10, 11, 15). This is a hint from a small sample, not a proof.

**Decision for milestone 3:** 200 words, overlap 40. It keeps the facts of multi-fact questions together, nearly fits the 256-token limit, and has the better strict hit@20 (10 against 8). 100 words stays a candidate and can be compared again with the faithfulness measure in milestone 4.

### Generation with citations, checked by hand (milestones 3 and 4)

**Setup.** For each of the 15 questions, the top 10 chunks (200 words, overlap 40) are put into a prompt with these rules: answer only from the numbered passages, cite the passages used like [2], and if the passages do not contain the answer reply with one fixed refusal sentence. The model is `gpt-5.4-mini-2026-03-17`. A prompt has about 2,950 tokens (run 1: 44,192 prompt tokens for all 15 questions). The answer key (`answer`, `evidence`) is never part of the prompt. A leak check confirms this: 0 leaks, and 11 of the 18 evidence strings are inside the retrieved chunks, which is legitimate retrieval. The whole set of 15 questions was run twice with the same prompts (run 1 and run 2), and the files are in `results/`.

**How the answers were labeled.** For every answer, one person read the cited passage(s) and decided whether the claim is supported by them. A refusal is detected by exact match with the refusal sentence. A correct answer from the model's memory that the cited passage does not support counts as unsupported (grounding rule above). The labels are in `results/labels_run1.json` and `results/labels_run2.json`, and `scripts/summarize.py` prints the counts below.

| | run 1 | run 2 |
|---|---|---|
| answerable (12): answered and supported by the cited passage | 10 | 10 |
| answerable: confident wrong answer with a citation (id 11) | 1 | 1 |
| answerable: refused although the answer exists (id 7) | 1 | 1 |
| unanswerable (3): correctly refused | 2 | 3 |
| unanswerable: answered without support (id 6) | 1 | 0 |

**What this shows**

- **Failures are of two kinds, and they are not equally bad.** The refusal on id 7 is a safe failure: its evidence sat at rank 13, outside the 10 passages, so the model said it could not find the answer. The answer on id 11 is a dangerous failure: asked how many titles Manchester City won from 2017–18 to 2023–24, both runs said 7 (the correct number, six, is in a sentence that was not retrieved, rank 15). The cited passage does not say 7, and in run 2 the answer lists only six seasons. When retrieval misses the key sentence, the model does not always refuse, and it can answer wrongly with a citation.
- **A true fact is not a supported answer.** In run 1, id 6 (kit supplier of Manchester City, which the corpus cannot answer) was answered "Puma ... [4]". Passage [4] does not mention Puma. The only Puma in the prompt is a sentence about the league's match ball. The answer matches the real world, but it came from the model's memory, with a false citation. In run 2 the same prompt produced a correct refusal.
- **The model is not deterministic.** 12 of the 15 answers differ in wording between the two runs, and 6 of 15 differ in meaning or in the passages cited. For the answerable questions the labels are identical in both runs (10, 1, 1). The only label that changed is id 6. One run per question would have hidden this.
- **Exact-evidence hit@k is a lower bound.** The retrieval table above counts a question as retrieved only when the exact evidence sentence is in the top k. Id 9 (who won the 2025–26 title) was answered correctly with a supported citation [4] although its two evidence strings were at ranks 16 and 19, because another passage states the same fact.

**Limits.** 15 questions, a single labeler, two runs, and one model and one prompt. One question is 8 percentage points of the answerable set, so these numbers show failure types and not precise rates. Some questions have several valid answers in the corpus (id 12, Salah's nicknames), so the labels use support by the cited passage and not a single expected string.

**To reproduce.** `python scripts/rag.py` asks the 15 questions and appends one JSON line per question to `results/rag_answers.jsonl` (move or delete an existing file first, because it appends). It makes real API calls.

## Attribution

The corpus text comes from Wikipedia and is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Articles used: Premier League; 2026–27, 2025–26 and 2024–25 Premier League; Arsenal F.C.; Liverpool F.C.; Manchester City F.C.; Erling Haaland; Mohamed Salah; Premier League records and statistics.

## Setup

Python 3.10. Install with `python -m pip install -r requirements.txt`. torch is pinned to 2.2.2 because it is the last version that runs on Intel Macs (no wheels for Python 3.13), and numpy to below 2 for the same reason.

API keys go in a `.env` file, which is git-ignored. Do not commit keys.
