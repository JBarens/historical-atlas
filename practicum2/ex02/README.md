# Exercise 0.2 (SQL) — diagnostic

Time: 20–30 minutes. **No AI at all** this time: no Claude, no Copilot suggestions, and no AI answers in search results. Allowed: the SQLite docs (sqlite.org/lang.html) and your own notes.

Do it in one sitting and note your start and end times.

## Setup

The database is `practicum2/ex02/hansard.db`, built from the corpus. Open it with:

    sqlite3 practicum2/ex02/hansard.db

Inside sqlite3, `.tables` and `.schema` show what's there.

## Tables

```text
speeches(doc_id PK, date 'yyyy-mm-dd', house 'commons'|'lords', speaker, debate_title, words)
speech_cases(doc_id -> speeches.doc_id, case_name)   -- one row per (speech, case); a speech can have 0..n cases
```

## Write these queries

Write them in `practicum2/ex02/queries.sql`, one per question. Put a comment line `-- Q1` and so on above each.

- **Q1.** How many speeches are there per house? Output `house, n`.
- **Q2.** The 5 speakers with the most words spoken about `mosul`. Output `speaker, total_words`, highest first.
- **Q3.** Per case, the first and last date it was discussed, and the number of distinct debates. Output `case_name, first_date, last_date, n_debates`, ordered by `first_date`.
- **Q4.** Speakers who spoke about **both** `mosul` and `vilna`. Output `speaker`, alphabetically.
- **Q5.** Per year (taken from `date`), the number of speeches that have **no** case at all. Output `year, n`.

## Before you write

Before you write anything, answer in one line each:
- **For Q5:** which JOIN type do you need, and why?
- **For Q4:** what's your approach?

Then write the queries, run them, and say "done", along with your start and end times.
