# Exercise 0.1 (Python) — diagnostic

Time: 30–45 minutes. No AI help (no Claude, no Copilot, no ChatGPT, no autocomplete that writes bodies).
Allowed: the Python docs (docs.python.org), your own notes, `help()` in the REPL.

## Problem

The corpus file `backend/data/corpus/hansard_speeches.jsonl` has one JSON object per line. Relevant fields:

- `speaker` (string)
- `house` (`"commons"` or `"lords"`)
- `cases` (list of strings, e.g. `["mosul"]`, may be empty)

We want to know who spoke most about a dispute.

## Task

Create `practicum2/ex01/speakers.py` with:

```text
top_speakers(path, case=None, house=None, n=5) -> Result
```

and a small command-line interface.

## Requirements

1. `Result` holds two things: `top` (a list of `(speaker, count)` pairs) and `skipped` (the number of malformed lines).
2. A speech counts if:
   - `case` is None, or `case` is in its `cases` list;
   - `house` is None, or the house matches case-insensitively (`"Lords"` matches `"lords"`).
3. Speaker names are stripped of surrounding whitespace. A speech with a missing or empty speaker is ignored, and is not counted as malformed.
4. A line that isn't valid JSON, or isn't a JSON object, counts as malformed: skip it and count it in `skipped`. Blank lines are ignored and are NOT malformed.
5. Sort by count (high to low), then by speaker name (A to Z) for ties, so the output is deterministic.
6. `n <= 0` raises `ValueError`. A missing file raises `FileNotFoundError`; don't swallow it.
7. Read the file line by line. Don't load it all into memory with `read()`.
8. Use type hints everywhere and the standard library only.
9. CLI: `python practicum2/ex01/speakers.py PATH [--case CASE] [--house HOUSE] [--n N]` prints one line per speaker as `count<TAB>speaker`, then `skipped: K` if K > 0.

## Before you code

Reply first with a 3–5 line plan:
- which data structure you'll use to count;
- how you'll represent `Result`;
- how you'll handle the errors in requirements 4 and 6.

## After you code

Tell me:
- how long it took;
- what you looked up, and where;
- what you're unsure about.

I'll review the code and run my own tests against it. Those tests are hidden on purpose.
