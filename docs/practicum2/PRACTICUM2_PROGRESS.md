# Practicum 2 progress (production engineering, engineer-first)

Read with PRACTICUM2_BRIEF.md at the start of every session.

## Now
Phase 0 (diagnostic). Phase 0 DONE (initial_engineering_assessment.md). MODE = HYBRID (Amendment 1 in the brief, 2026-12-11): Jasper specs, AI implements, Jasper reviews, tests, debugs and explains; ~45 h; weight on Phases 7-13. NOW: Phase 1 step 1 issued 2026-12-11: practicum2/phase1/answers.md (5 read-the-code questions on /api/ask trace, invite-code day limit 429, Anthropic timeout retries, spend cap before/after + concurrency risk, request log contents), no AI, file:line answers. Then step 2: subagent writes architecture_audit.md with planted errors, Jasper reviews. Open from Phase 0: none blocking. At next session START: brief Jasper on where we are (he asked). 0.1 Python done (class B, see below). 0.2 SQL issued (practicum2/ex02, SQLite, strictly no AI, timed); waiting. Open from 0.1: choose a (errors='replace') vs b (strict per-line decode) with reasoning; duplicate n-check in main().

## Code provenance
- A = written by Jasper (practicum2/ and any file he authors; record path + commit here)
- B = AI-generated, reviewed by Jasper
- C = existing code (everything in backend/, eval/, frontend/ before practicum 2: written by Claude in practicum 1)

| Item | Path | Class | Commit | Notes |
|---|---|---|---|---|
| Ex 0.2 SQL queries | practicum2/ex02/queries.sql | A | | ~1 h, no AI |
| Ex 0.3 FastAPI app | practicum2/ex03/app.py | A | | ~1.5 h net, no AI (hints from Hermes) |
| Ex 0.4 tests | practicum2/ex04/test_app.py | A (expected values for sample test from Hermes) | | ~4 h net |
| Ex 0.5 rate-limit fix + tests | practicum2/ex05/rate_limit.py (fix), test_rate_limiter.py | A | | ~1.5 h net, Google |
| Ex 0.6 run_batch | practicum2/ex06/batch.py | A | | ~2 h net incl. tests |
| Ex 0.6 tests | practicum2/ex06/batch_test.py | B (AI-written, Jasper adjusted) | | |
| Ex 0.1 top_speakers + CLI | practicum2/ex01/speakers.py | B (AI suggested code; Jasper adjusted, fixed CLI exit code himself) | see log | ~2 h, Stack Overflow + docs + AI |

## Phase 0 findings so far (repo inspection, no code changed)
- Serving path: backend/main.py (FastAPI: /api/ask, /api/demo, /api/cases, /api/borders, /api/moments, /api/health) -> pipeline.answer(); access.py (invite codes, in-memory rate limits, daily spend cap); observability.py (JSONL logs + spans); 93 backend tests (mocked).
- Retrieval serves from numpy + rank_bm25 in memory. PostgreSQL is NOT in the serving path: the old SQLAlchemy layer is in archive/, pgvector table eval_chunks exists only in the local container historical-atlas-db-1 (eval experiments). Relevant for Phase 4: a database feature has to be (re)introduced with a real reason (e.g. users/API keys for Phase 6, conversation/request store).
- No auth beyond invite codes; no async in the request path (answer() is sync, called from a sync FastAPI route); Dockerfile exists (Claude-written, HF Spaces target); CI = GitHub Actions (fast gate + LLM-contract + manual full eval); no Azure.

## Competence matrix (observed only)
| Area | Level | Evidence |
|---|---|---|
| Python | NEEDS GUIDANCE | 0.1: first own attempt (27 Nov) had basic errors (os.environ['PATH'] as file path, iterating a joined path string, json.load on a string, unused numpy); final version AI-assisted. Explain-back: sort key half, `with` half (missed: closes on exception), UTF-8 decode error wrong (said JSONDecodeError; is UnicodeDecodeError at iteration), Counter vs dict half (dict raises KeyError). Fixed CLI (sys.exit(2), stderr) after a level-1 hint. |
| SQL | NEEDS GUIDANCE | 0.2 (no AI, ~1 h vs 20-30 min target, class A): plan needed ~6 level-1 hints (INNER vs LEFT for anti-join, = NULL vs IS NULL, row-level AND, WHERE vs HAVING, COUNT vs COUNT DISTINCT, DISTINCT keyword). First file: ; after every clause, unquoted string literals, invented columns. Converged after 3 review rounds: Q1,Q2,Q4,Q5 correct; Q3 open (missing case_name, wrong DISTINCT column). Explain-back ON vs WHERE in LEFT JOIN: mostly right. |
| HTTP/APIs | NEEDS GUIDANCE | 0.3 (no AI, ~1.5 h net, class A): ~6 review rounds. Initial: query string in route, file path as query param (path traversal), `or None` misconception, bare except, dict.update returns None, 200/404 for invalid input, 502 vs 503. Ended with full correct error contract (422/404/503/200), Query(ge,le), getenv default. Open: top as tuples not objects; normalized house unused. Explain-back on retry semantics reversed (thought 503 not retried, 422 = resubmit). |
| Debugging | NEEDS GUIDANCE | 0.5 (rate limiter, unfamiliar code; Google, no AI; ~1.5 h net, class A): first repro created a new limiter per request (reproduced the restart workaround, not the bug); remaining() clamp hid growth; first hypothesis wrong (blamed prune). After a guided trace: correct root cause (refused requests appended), fix introduced off-by-one (<= after moving append) then wrong return value; both caught by tests. 8 tests incl. a real regression test (fails on original, passes on fix; verified). Also: nvim swap files broke DAP stepping. 0.3: found 'Result not subscriptable' himself with nvim-dap (called it 'not callable'). Did not read tracebacks unprompted; relied on reviewer runs. |
| Async | NEEDS GUIDANCE | 0.6 (~2 h net; implementation Google = A, tests AI = B): Semaphore + wait_for + per-item capture correct; BatchResult/type-name fixes after review; commented out a failing assert (corrected). Explain-back: timeout placement half, CancelledError wrong, asyncio += race wrong. |
| Testing | NEEDS GUIDANCE | 0.4 (no AI, Google/docs, ~4 h net vs 30 min target, class A except expected values for the sample-corpus test = level-4 hint): first draft had test names pytest would not collect, params sent as headers, Response treated as dict, client-set config (path traversal again), fixtures imported, asserts that cannot fail. Ended: 15 tests passing, parametrize for n boundaries (found himself), monkeypatch.setattr on module, tmp_path corpus; test caught the 0.3 contract bug (top as tuples) and he fixed the app. Explain-back: import-time config right; boundary test right; claimed sample test would catch a blank-line regression (it would not: skipped is never asserted). |

## Log
- 2026-11-23: brief saved verbatim; repo inspected (read-only); exercise 0.1 issued.
- 2026-12-08: 0.1 reviewed: hidden tests 12/12 on the AI-assisted version; real bug found in explain-back (invalid UTF-8 crashed the run), Jasper fixed with errors='replace' (corrupt names can still slip through); CLI fixed. Adjustment: remaining diagnostics are short, timed, strictly no AI, so they measure the independent baseline. Hidden tests live in ~/.hermes/practicum2_hidden/ (scratch is pruned).
- 2026-12-08: 0.2 SQL done without AI (~1 h); 4/5 correct after 3 review rounds, Q3 open.
- 2026-12-09: 0.3 HTTP done (class A); nvim-dap FastAPI config added to ~/.config/nvim/init.lua (tooling). 0.4 testing issued.
- 2026-12-09: 0.4 testing done (15 passing, class A). 0.5 debugging issued (rate limiter, unfamiliar code).
- 2026-12-11: 0.5 debugging done (regression test verified against original). 0.6 async issued.
- 2026-12-11: 0.6 async done; Phase 0 assessment written.
- 2026-12-11: Jasper chose hybrid mode B (Amendment 1); strict mode judged too slow for the value.
- 2026-12-11: Phase 1 step 1 issued; Jasper continues tomorrow and wants a re-brief.
- 2026-12-18: Jasper asked for a premium interactive course instead of chat+nvim tabs. Decided: local app Atlas Engineering Academy (~/personal/atlas-academy, local git, no remote): real PTY terminal (xterm.js) with his nvim, dashboard, lessons Learn/Do/Check/Explain/Submit, hints L1-5 recorded, Hermes reviews submissions in chat (no in-app LLM), MVP = shell + dashboard + P0 review + P1 (3 exercises). State: atlas-academy/state/progress.json (Hermes writes reviews there). Built by 2 subagents (platform, content) 2026-12-18.
- 2026-12-18: v2 direction: do-first interactive lessons, 3 interleaved tracks (AI foundations / production engineering / FDE skills), 12+ h/week ~2 months (~80-100 h), Phase 0 = baseline page. See atlas-academy/SPEC.md v2 section.
- 2026-12-18 evening: RESUME NOTE. Jasper offline. Academy v2 subagents (deleg_c956c42e: platform sa-0, content sa-1) were still running and told to WIP-commit; they die if the laptop sleeps. On resume: (1) delegate_task list / check git log in ~/personal/atlas-academy and ~/personal/atlas-labs plus RESUME_PLATFORM.md / content/RESUME_CONTENT.md; (2) finish or re-dispatch only the missing parts; (3) verify myself (backend pytest, npm build, academy start, screenshots, run a lab step); (4) brief Jasper, then he starts week 1 (A1 neural net, B1 code reading). Decisions today: no platform freeze but a reflection checkpoint after the first weeks; CNN/mini-GPT stay; all 5 Claude certs.
- 2026-12-21: Academy v2 finished and verified by Hermes (builds, tests, screenshots); real state migrated on start; Jasper starts week 1 (A1) in the app.
