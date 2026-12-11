# Exercise 0.3 (HTTP/API). No AI. Docs allowed: fastapi.tiangolo.com, MDN. Note start/end time.
#
# Build a FastAPI app exposing your 0.1 function:
#   GET /speakers?case=mosul&house=lords&n=5
#   200 -> {"case": "mosul", "house": "lords",
#           "top": [{"speaker": "...", "count": 6}, ...], "skipped": 0}
#
# Requirements
# 1. Import top_speakers from practicum2/ex01/speakers.py (don't copy it).
#    Corpus path from env var CORPUS_PATH, default backend/data/corpus/hansard_speeches.jsonl
# 2. case, house optional. n optional, default 5, must be 1..50.
# 3. house must be "commons" or "lords" (case-insensitive); anything else = client error.
# 4. Unknown case (known: aland, vilna, upper_silesia, mosul, greco_bulgarian) -> 404 + JSON error body.
# 5. Corpus file missing on the server -> 503 + JSON error body, not a 500 traceback.
# 6. GET /health -> {"status": "ok"}
#
# Run (from the repo root):
#   uv run --with fastapi --with uvicorn uvicorn practicum2.ex03.app:app --port 8100
#   curl -i "localhost:8100/speakers?case=mosul&n=3"
#
# Answer before coding (in chat):
#   a. status code for n=0, house=parliament, case=atlantis, missing corpus file? why?
#   b. why is missing file 5xx but n=0 4xx? who is at fault?
#   c. how do you make n reject 0 and 51 without writing an if yourself?



from fastapi import FastAPI, Query, HTTPException
from practicum2.ex01.speakers import top_speakers
from typing import Annotated
import os

path = os.getenv("CORPUS_PATH", "backend/data/corpus/hansard_speeches.jsonl")
app = FastAPI()
known_cases = ["aland", "vilna", "upper_silesia", "mosul", "greco_bulgarian"]
allowed_houses = {"commons", "lords"}

@app.get("/speakers")
def retrieve_top_speakers(
        case: str | None = None,
        house: str | None = None,
        n: Annotated[int, Query(ge=1, le=50, description="Amount of speakers (1:50)")] = 5
        ):
    if case is not None:
        if case not in known_cases:
            raise HTTPException(status_code=404, detail=f"Unknown case. Known cases: {known_cases}")
    if house is not None:
        normalized = house.lower()
        if normalized not in allowed_houses:
            raise HTTPException(status_code=422, detail="House should be commons or lords.")
    try: 
        result = top_speakers(path=path, case=case, house=house, n=n)
        top = [{"speaker": speaker, "count": count} for speaker, count in result.top]
        return {"case": case, "house": house, "top": top, "skipped": result.skipped}
    except FileNotFoundError:
        raise HTTPException(status_code=503, detail="File not found.")


@app.get("/health")
def get_health():
    return {"status": "ok"}



