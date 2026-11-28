# football-rag-eval

A small retrieval-augmented question-answering system over Premier League articles, built to **measure** how well it works, not only to demo it.

**Status: in progress.** Milestone 1 (corpus and question set) is done. No retrieval or answer results exist yet, and none are claimed here.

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
- [ ] 2. Chunking and retrieval baseline, hit@3 (no language model)
- [ ] 3. Generation with citations
- [ ] 4. Faithfulness and refusal-rate evaluation

## Attribution

The corpus text comes from Wikipedia and is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Articles used: Premier League; 2026–27, 2025–26 and 2024–25 Premier League; Arsenal F.C.; Liverpool F.C.; Manchester City F.C.; Erling Haaland; Mohamed Salah; Premier League records and statistics.

## Setup

API keys go in a `.env` file, which is git-ignored. Do not commit keys.
