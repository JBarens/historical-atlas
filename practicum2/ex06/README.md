# Exercise 0.6 (Async) — diagnostic (last one)

Time: about 45 minutes net. No AI. Allowed: docs.python.org (asyncio), Google, your own notes.
Note net time.

## Problem
The Atlas needs to call a slow external service for many documents (think: re-embedding 20 chunks,
or asking an LLM to summarise 20 debates). Calling them one by one is too slow; calling all 20 at
once would hit the provider's rate limit. You need BOUNDED concurrency.

## Task
Create practicum2/ex06/batch.py with:

    async def run_batch(ids, fetch, max_concurrency=5, timeout=2.0) -> BatchResult

- `ids`: list of strings.
- `fetch`: an async function `fetch(id) -> str` (you do not write it; tests pass a fake one).
- Returns `BatchResult` with `results: dict[str, str]` (id -> value) and `errors: dict[str, str]`
  (id -> short error description).

## Requirements
1. At most `max_concurrency` fetches run at the same time. Never more.
2. Each fetch gets at most `timeout` seconds. A fetch that takes longer is cancelled and recorded in
   `errors` as "timeout".
3. A fetch that raises an exception is recorded in `errors` (exception type name is enough).
   One failing id must NOT stop or cancel the others.
4. Every id ends up in exactly one of `results` or `errors`.
5. Standard library only (asyncio).

## Then write practicum2/ex06/test_batch.py (pytest) proving:
a. 20 ids, each fake fetch sleeps 0.2 s, max_concurrency=5  -> total time about 0.8 s (not 4 s, not 0.2 s).
b. The number of fetches running at once never exceeds max_concurrency
   (hint: your fake fetch can count how many are "inside" at the same time).
c. A slow id (sleeps 5 s) with timeout=0.5 ends up in errors as "timeout", and the others still succeed.
d. An id whose fetch raises ValueError ends up in errors; the others still succeed.

To run async code from a normal pytest test, `asyncio.run(...)` inside the test is fine.

## Before you code (one line each)
1. Which asyncio tool limits how many coroutines run a section of code at the same time?
2. Which asyncio tool puts a time limit on one awaitable?
3. If inside your fake fetch you used time.sleep(0.2) instead of await asyncio.sleep(0.2),
   what would happen to test (a), and why?
