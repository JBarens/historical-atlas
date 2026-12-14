# Initial engineering assessment (Practicum 2, Phase 0)

Date: 2026-12-11. Assessor: Hermes (instructor). Basis: six timed diagnostic exercises (practicum2/ex01-ex06), the code Jasper wrote, review rounds, and explain-back answers. Levels come from what I observed, not from self-assessment.

## Summary

Jasper's design judgement is ahead of his implementation skill. His plans and root-cause explanations are often close to right. Turning them into working code takes 3-8x the target time and several review rounds. **Every area is NEEDS GUIDANCE.** No area is yet at CAN IMPLEMENT WITH REFERENCES.

The good news is that he improved within each exercise. By 0.4-0.6 he was finding pytest features himself (parametrize, monkeypatch, tmp_path), and his tests caught his own bugs twice.

## Results per exercise

| # | Area | Net time (target) | AI | Outcome | Review rounds | Explain-back |
|---|---|---|---|---|---|---|
| 0.1 | Python (JSONL top speakers + CLI) | ~2 h (30-45 min) | **Yes, AI suggested code** (class B) | 12/12 hidden tests | 3 | 1 wrong (UTF-8 decode error location), 3 half |
| 0.2 | SQL (5 queries, joins/aggregates) | ~1 h (20-30 min) | No (A) | 5/5 correct | 4, plus ~6 level-1 hints on the plan | ON vs WHERE in LEFT JOIN: mostly right |
| 0.3 | HTTP/API (FastAPI endpoint, error contract) | ~1.5 h (30 min) | No (A) | Full contract correct: 422/404/503/200 | ~6 | Retry semantics of 422 vs 503 reversed |
| 0.4 | Testing (pytest for own API) | ~4 h (30 min) | No, Google (A); expected values in one test were a level-4 hint | 15 tests passing; caught a real contract bug | ~6 | Wrongly thought a test would catch a regression it never asserted on |
| 0.5 | Debugging (unfamiliar rate limiter) | ~1.5 h (30 min) | No, Google (A) | Correct root cause; fix plus a regression test verified against the original | ~6, plus a trace table | Root cause and the "restart fixes it" explanation correct |
| 0.6 | Async (bounded concurrency, timeouts) | ~2 h (45 min) | **Implementation: Google (A). Tests: AI** (class B) | 4/4 after fixes | 4 | 1 half, 2 wrong (CancelledError, asyncio races) |

## Competence matrix (after Phase 0)

| Area | Level | Key evidence |
|---|---|---|
| Python | NEEDS GUIDANCE | Unaided first attempt had fundamental errors (env PATH as a file path, iterating a string, `json.load` on a string). `or None` misconception. `dict.update` returns None. Unhashable dict key. Strong at the end of 0.1 only with AI. |
| SQL | NEEDS GUIDANCE | Concepts arrive with hints (anti-join with LEFT JOIN plus IS NULL, HAVING, COUNT DISTINCT). First draft had `;` after every clause, unquoted literals, and invented columns. Correct after review. |
| HTTP/APIs | NEEDS GUIDANCE | Put the query string in the route. Exposed a client-controlled file path (path traversal). Chose 502 instead of 503 and 200/404 instead of 422. Ended with a correct contract. Retry semantics still shaky. |
| Testing | NEEDS GUIDANCE | First drafts: tests pytest would not collect, parameters sent as headers, asserts that cannot fail, fixtures imported. Commented out a failing assert in 0.6. Strengths: parametrize, monkeypatch, tmp_path, partition checks, and a verified regression test. |
| Debugging | NEEDS GUIDANCE | Used nvim-dap to find a TypeError. First hypotheses often wrong; needed a guided trace. Does not habitually run tests or read tracebacks before asking for review (flagged three times). |
| Async | NEEDS GUIDANCE | Semaphore, wait_for and per-item exception capture correct. Misunderstands the concurrency model: thinks `+=` races in asyncio; does not know CancelledError semantics. |

## Strengths

- Good problem decomposition and design instincts when asked to plan first. Example: chose option b, server-side validation, for a case-insensitive house and defended it.
- Reacts well to hints: almost every level-1 hint led to a correct fix.
- Honest about AI use when asked directly. This makes the record trustworthy.
- Learns tools quickly: nvim-dap, pytest fixtures and parametrize, git stash for regression checks.
- Notices data issues: entity duplicates such as Cecil and Kenworthy.

## Weaknesses and missing fundamentals

1. **Python semantics:** truthiness and boolean precedence (`x not in y or None`), what functions return (`update`, implicit None), hashability, Path vs str, the import system and sys.path (script vs `-m`).
2. **Reading the machine's feedback:** asks "check?" before running pytest or reading the traceback. Error wording is read loosely ("not callable" vs "not subscriptable").
3. **Tests that test something:** asserting what matters, keeping one behaviour per test, and never silencing a red test.
4. **HTTP semantics:** 4xx vs 5xx in terms of who should act and whether to retry; query vs path vs header; server config vs client input.
5. **SQL fluency:** syntax from memory, and GROUP BY/HAVING without prompting.
6. **The async model:** a single-threaded event loop, scheduling at `await`, cancellation as BaseException, blocking calls inside async code.
7. **Speed:** 3-8x the target time on every exercise.

## Where AI reliance is highest

- Writing a first working version from a blank file in Python (0.1).
- Test scaffolding for async code (0.6).
- When stuck, the reflex is to ask for the answer, e.g. "make test_corpus_sample yourself", rather than to bisect, print or trace first.

## Adjustments to the practicum (proposal; Jasper decides)

1. **Timebox:** the 30-45 h target is not realistic at the observed pace. Expect 70-90 h, or keep about 45 h and cut scope (see item 4).
2. **Standing rules for every exercise:**
   - (a) Run the tests and read the full output before asking for review.
   - (b) Quote the exact error line when stuck.
   - (c) No commented-out asserts.
   - (d) State AI use per file.
3. **Daily 20-minute no-AI kata** (Python and SQL fundamentals, from this list) during Phases 1-4. Repetition is what makes syntax independent.
4. **Phase weighting:**
   - Phase 1 (codebase comprehension) and Phase 2 (Python): keep, and extend Phase 2.
   - Phase 3 (API): shorten. 0.3 covered half of it; focus on contracts, pagination and idempotency.
   - Phase 4 (SQL): keep in full.
   - Phase 5 (async): keep, with the focus on the event-loop model and the async-def-plus-blocking-I/O trap.
   - Phase 6 (auth): keep.
   - Phases 7-13: keep, but use the smallest viable Azure setup.
   - Phase 12 (performance): can merge with Phase 10 (observability).
5. **Re-test** the same six areas with fresh exercises at the end of Phase 5 and at the end of Phase 14 to measure progress.

## Explain-back corrections still to internalise (from 0.6)

- **A timeout outside the semaphore** also counts the queue wait. Item 20 would time out even though its own fetch is fast: a false timeout.
- **CancelledError is a BaseException.** `except Exception` correctly lets it through. If it were swallowed, cancelling the batch (client disconnect, shutdown, an outer timeout) would not stop the workers.
- **asyncio is single-threaded,** and tasks only switch at `await`. `running += 1` has no await, so it cannot race. With threads it can, and some (not all) updates may be lost; fix with `threading.Lock`.

## Decision (2026-12-11)
Jasper chose hybrid mode (brief Amendment 1): about 45 h, AI implements, Jasper specifies, verifies, debugs and explains; a weekly no-AI kata replaces the daily kata; the re-test at the end of Phase 5 and Phase 14 measures review, testing and debugging, not syntax.
