# Exercise 0.4 (Testing) — diagnostic

Time: about 30 minutes net. No AI. Allowed: docs.pytest.org, FastAPI "Testing" docs, your own notes.
Note start/end time.

## Task
Write practicum2/ex04/test_app.py: pytest tests for YOUR exercise 0.3 app (practicum2/ex03/app.py).

Run from the repo root (in practicum2-env; pip install pytest httpx if missing):

    python -m pytest -q practicum2/ex04

## Requirements
1. Use FastAPI's TestClient (no running server, no curl).
2. At least 8 tests. Together they must cover:
   - a happy path that checks the response SHAPE (keys case, house, top, skipped), not just the status code
   - n boundaries: 1 and 50 accepted, 0 and 51 rejected
   - house: case-insensitive accepted, invalid rejected
   - unknown case -> 404
   - missing corpus file -> 503, WITHOUT deleting or renaming the real corpus file
   - /health
3. At least one test must use a small corpus YOU create in the test (pytest's tmp_path),
   so you know the exact expected counts. Do not depend on counts in the real corpus.
4. Each test checks one behaviour and has a name that says what it checks.
5. Tests must not depend on each other or on the order they run in.

## Before you code (one line each)
a. How will you point the app at your own small corpus (requirement 3) or at a missing file (the 503 test)?
   Look at WHEN your app reads CORPUS_PATH. Does that make it easy or hard?
b. Name one bug a happy-path-only test suite would miss in your 0.3 code.
