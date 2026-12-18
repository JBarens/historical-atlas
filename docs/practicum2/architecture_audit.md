# Historical Atlas: architecture audit

Prepared by an AI assistant from a read of the repository (branch `main`, December 2026). Scope: the serving path in
`backend/`, its tests, configuration, CI and deployment. `eval/` is covered only where the serving path imports it.

> Status: draft for engineering review. Verify before sharing outside the team.

## 1. Overview

Historical Atlas answers questions about five League of Nations disputes (1920-1926) from Hansard speeches and FRUS
documents. Each claim in an answer names its source (a retrieved passage, the earlier conversation or a tool
result), and a map shows the dated borders for the dispute.
One container serves both the FastAPI backend and the built React frontend.

```
browser (React + MapLibre, frontend/src)
   |  POST /api/ask  {question, history}  + header X-Invite-Code
   v
backend/main.py  ask()
   |-- access.py      invite code, per-code limits, daily spend cap (in memory)
   |-- pipeline.py    answer():
   |                    rewrite_and_route  (Haiku, only when there is history)
   |                    retrieve_candidates (dense + BM25, fused with RRF)
   |                    rerank              (Haiku orders the top 20, keeps 5)
   |                    generate            (Haiku, grounded, inflation tool)
   |                    _log_request -> observability.write_event (JSONL)
   v
JSON response: answer, claims, sources, case, countries
```

## 2. Entry points

- **Production:** the container runs `uvicorn main:app --app-dir backend --host 0.0.0.0 --port 7860` (`Dockerfile`).
- **App start:** importing `backend/main.py` loads `backend/.env`. The FastAPI lifespan starts a background thread,
  `_warm()`, that loads the corpus and, unless `SKIP_PRELOAD=1`, the retrieval index. Until that finishes,
  `GET /api/health` returns 503, and an admitted `POST /api/ask` gets 503 `warming`.
- **CLIs:** `backend/metrics.py` aggregates the request log (p50/p95 latency, error rate, cost);
  `backend/scripts/make_invite_code.py` creates an invite code and prints its sha256 entry;
  `deploy/build_static_space.py` builds the static demo Space.

## 3. API routes (`backend/main.py`)

| Method and path | Invite code | Behaviour |
|---|---|---|
| `GET /api/health` | no | 200 `{status: "ok", live}` once warmed; 503 while warming or after a load error. `live` is false when no invite codes are configured or the spend cap is reached. |
| `GET /api/demo` | no | Stored example conversations; no model calls. |
| `POST /api/ask` | yes, `X-Invite-Code` | Body `{question (max 4000 chars), history (max 40 turns)}`. Calls `pipeline.answer()` and returns answer, claims, sources, case and countries. |
| `GET /api/cases`, `/api/borders`, `/api/moments` | no | Static map data from `backend/data/static/`; borders are sent with a one-day cache header. |
| `GET /{path}` | no | Serves the built frontend; only files inside `frontend/dist` are returned, anything else gets `index.html`. |

Errors use one JSON shape, `{status: "error", code, message, request_id}` (`_err()`). A request body that fails
Pydantic validation gets FastAPI's standard 422.

## 4. Business logic

**Access control (`backend/access.py`).** Invite codes are never stored in clear: `INVITE_CODES_SHA256` holds sha256
digests, each optionally prefixed with a label. `Access.admit()` runs its checks in this order:

1. no code: 401 `invite_required`; unknown code: 401 `invite_invalid`;
2. daily spend cap reached: `admit()` raises 429 `daily_cap`, so clients treat it like any other rate limit and back off;
3. more than the per-minute limit (default 5 per code): 429 `rate_minute`;
4. more than the per-day limit (default 50 per code, per UTC day): 429 `rate_day`.

All counters live in process memory behind a `threading.Lock`; a restart resets them. The docstring states this is
correct for a single instance only.

**Answer pipeline (`backend/pipeline.py`).** Code owns the control flow; Claude (Haiku) only produces content.

- `rewrite_and_route()` runs only when there is history: one call that returns a standalone query, whether retrieval
  is needed, and whether the turn is a pure inflation calculation.
- `retrieve_candidates()`: nomic-embed-text-v1.5 dense search plus BM25, depth 100 each, fused with RRF (k = 60).
- `rerank()`: Haiku orders the RRF top 20 (`RERANK_N = 20`); the top 5 go to the generator.
- `generate()`: strict grounding, per-claim citations, and one code-executed tool, `adjust_for_inflation`, with at most
  2 tool round-trips before a forced final answer. A currency guard returns `needs_clarification` when the model
  calls the inflation tool for a question that names a non-GBP currency.
- `validate_output()` checks the answer tool's output in code before anything is returned.

**Map helpers.** `backend/cases.py` detects the dispute case with keyword rules (falling back to the corpus case
tags of the retrieved documents), and `backend/countries.py` maps country names in the validated answer and claims
to CShapes states. Both are deterministic: no model call.

## 5. Data access

- **Corpus:** `backend/data/corpus/*.jsonl`, read into memory once per process (by `main.docs()` and by
  `pipeline._index()`).
- **Dense retrieval:** at request time `pipeline._dense()` queries PostgreSQL with pgvector (table `eval_chunks`);
  the file `backend/data/index/nomic-embed-text-v1.5_speech150.npy` is the export used to load that table.
- **Lexical retrieval:** a `rank_bm25` index built in memory once per process, together with the dense index.
- **Map data:** static files in `backend/data/static/`. **Inflation series:** `backend/data/reference/cdko.csv`.
- **Writes:** none, apart from the request log.

## 6. Configuration

| Variable | Default | Read in |
|---|---|---|
| `ANTHROPIC_API_KEY` | none (required for live answers) | the Anthropic SDK client; also used by `observability.redact()` |
| `INVITE_CODES_SHA256` | empty: live mode off | `access.py` |
| `RATE_LIMIT_PER_MIN` / `RATE_LIMIT_PER_DAY` | 5 / 50 | `access.py` |
| `DAILY_SPEND_CAP_USD` | 2.00 | `access.py` |
| `OBS_LOG_PATH` | `backend/logs/requests.jsonl` | `observability.py` |
| `ALLOWED_ORIGINS` | empty: no CORS middleware | `main.py` |
| `FRONTEND_DIST` | `frontend/dist` | `main.py` |
| `SKIP_PRELOAD` | unset | `main.py` (tests set it to `1`) |

Secrets come from `backend/.env` locally; the file is excluded by both `.gitignore` and `.dockerignore`.

## 7. Dependencies

`backend/requirements.txt`: fastapi, uvicorn[standard], anthropic, python-dotenv, fastembed 0.9.x, numpy,
rank-bm25 0.2.2. The pipeline also imports prompt and tool modules from `eval/` at import time, which is why the
image copies `eval/*.py`. Frontend: React 19 and MapLibre GL.

## 8. Tests

- `backend/tests/` (pytest): API layer with `pipeline.answer()` mocked (`test_api.py`), pipeline and failure policy with
  a scripted fake client and an injected clock (`test_pipeline.py`, `test_failures.py`), observability, security,
  currency guard, inflation tool and gazetteer. No test calls the real API.
- `backend/tests/conftest.py` points `OBS_LOG_PATH` at a temporary file for every test, so tests never write to the
  real log.
- `eval/ci/` holds the gate self-tests and the fast retrieval gate.

## 9. Deployment and CI

- **Image:** two stages. `node:22-slim` builds the frontend; `python:3.12-slim` runs the app as a non-root user
  (uid 1000) on port 7860, the Hugging Face Spaces convention. The embedding model is baked into the image so a cold
  start does not download it. The image sets `OBS_LOG_PATH=/tmp/requests.jsonl`.
- **Public demo:** a static Space built by `deploy/build_static_space.py`: frontend only, replaying stored
  conversations, no backend and no API key.
- **CI (`.github/workflows/ci.yml`, every push and pull request):** the mocked pytest suite, the gate self-tests and
  the zero-tolerance retrieval gate, plus an `llm-contract` job that fails when prompts, model names or tool schemas
  change without an approved full eval. `full-eval.yml` runs the paid full evaluation on manual dispatch only.
- There is no Azure or Kubernetes configuration in the repository.

## 10. Logging and observability

- `pipeline.answer()` writes one JSON line per call via `_log_request()` and `observability.write_event()`.
  Requests refused by `access.admit()` never reach `answer()`, so they are not logged.
- A record holds the request id, status and error cause, retries, routing decisions, retrieval candidates and rerank
  order, chunk ids, token counts, estimated cost (at assumed prices), per-stage latency and the span tree.
- Privacy: `observability.redact()` removes the question text and the conversation history before the line is
  written, so the log holds metadata only and can be shared with an operations team.
- Logging must never break a request: `write_event()` catches any exception, reports it on stderr and returns False.

## 11. Error handling

- `pipeline.answer()` never raises by contract. Every failure becomes a non-success status (`error`, or
  `invalid_input` for oversized or malformed input) with a user-facing message from `USER_MESSAGES`; `main.ask()`
  wraps the call in a second guard that returns 500 `internal`. When the pipeline fails, `/api/ask` still answers
  with HTTP 200, and the body says `status: "error"` with the message.
- Every Anthropic call goes through `call_with_retries()`: per-call timeout 12 s and a total budget of 20 s per
  `answer()`. Timeouts, connection errors and HTTP 408, 429, 500, 502, 503, 504 and 529 get up to 3 retries after
  the first attempt (at most 4 calls), with backoff of 1, 2 and 4 s plus 0-1 s jitter or the `retry-after` header,
  and never sleep past the budget. Other status codes are not retried. The SDK's own retries are switched off.
- A malformed generator output (missing or invalid answer tool, or `stop_reason` `max_tokens`) is retried exactly once.
- Tool errors are returned to the model as structured errors; they are not retried by code.

## 12. Cost tracking

The cost of each Claude call is estimated from its token usage at assumed Haiku prices. `pipeline.answer()` adds it to
the day's spend with `access.record_cost()` straight after each call, so the total is current while a request is still
running and the cap can stop a long request between stages.

## Open questions for the team

- The limits and the spend total are per process; scaling out to several instances would multiply them.
- The request log has no rotation or retention policy.
