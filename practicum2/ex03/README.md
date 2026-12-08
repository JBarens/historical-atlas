# Exercise 0.3 (HTTP/API) — diagnostic

Time: about 30 minutes. No AI. Allowed: fastapi.tiangolo.com docs, MDN (HTTP status codes), your own notes.
Note start/end time.

## Task
Create practicum2/ex03/app.py: a FastAPI app that exposes your exercise 0.1 function over HTTP.

    GET /speakers?case=mosul&house=lords&n=5

Response 200, JSON:

    {"case": "mosul", "house": "lords", "top": [{"speaker": "...", "count": 6}, ...], "skipped": 0}

## Requirements
1. Import top_speakers from your 0.1 code (do not copy it). The corpus path comes from an
   environment variable CORPUS_PATH, defaulting to backend/data/corpus/hansard_speeches.jsonl.
2. case and house are optional. n is optional, default 5, must be 1..50.
3. house must be "commons" or "lords" (case-insensitive). Anything else: a client error.
4. An unknown case (no speech has it) returns 404 with a JSON error body.
   Known cases: aland, vilna, upper_silesia, mosul, greco_bulgarian.
5. If the corpus file is missing on the server: 503 with a JSON error body, not a 500 traceback.
6. A GET /health endpoint returning {"status": "ok"}.

## Run it
    uv run --with fastapi --with uvicorn uvicorn practicum2.ex03.app:app --port 8100
    curl -i "localhost:8100/speakers?case=mosul&n=3"

## Before you code (one line each)
a. Which status code for n=0, for house=parliament, for case=atlantis, for a missing corpus file? Why each?
b. Why is a missing corpus file a 5xx and n=0 a 4xx? Who is "at fault" in each case?
c. How will you make n reject 0 and 51 without writing an if-statement yourself?
