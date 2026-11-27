# Practicum 2 progress (production engineering, engineer-first)

Read with PRACTICUM2_BRIEF.md at the start of every session.

## Now
Phase 0 (diagnostic). Exercise 0.1 (Python) handed out; waiting for Jasper's attempt.

## Code provenance
- A = written by Jasper (practicum2/ and any file he authors; record path + commit here)
- B = AI-generated, reviewed by Jasper
- C = existing code (everything in backend/, eval/, frontend/ before practicum 2: written by Claude in practicum 1)

| Item | Path | Class | Commit | Notes |
|---|---|---|---|---|

## Phase 0 findings so far (repo inspection, no code changed)
- Serving path: backend/main.py (FastAPI: /api/ask, /api/demo, /api/cases, /api/borders, /api/moments, /api/health) -> pipeline.answer(); access.py (invite codes, in-memory rate limits, daily spend cap); observability.py (JSONL logs + spans); 93 backend tests (mocked).
- Retrieval serves from numpy + rank_bm25 in memory. PostgreSQL is NOT in the serving path: the old SQLAlchemy layer is in archive/, pgvector table eval_chunks exists only in the local container historical-atlas-db-1 (eval experiments). Relevant for Phase 4: a database feature has to be (re)introduced with a real reason (e.g. users/API keys for Phase 6, conversation/request store).
- No auth beyond invite codes; no async in the request path (answer() is sync, called from a sync FastAPI route); Dockerfile exists (Claude-written, HF Spaces target); CI = GitHub Actions (fast gate + LLM-contract + manual full eval); no Azure.

## Competence matrix (observed only)
| Area | Level | Evidence |
|---|---|---|
| Python | NOT TESTED | |
| SQL | NOT TESTED | |
| HTTP/APIs | NOT TESTED | |
| Debugging | NOT TESTED | |
| Async | NOT TESTED | |
| Testing | NOT TESTED | |

## Log
- 2026-11-23: brief saved verbatim; repo inspected (read-only); exercise 0.1 issued.
