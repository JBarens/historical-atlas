# Exercise 0.5 (Debugging) — diagnostic

Time: about 30 minutes net. No AI. Allowed: Python docs, your debugger (nvim-dap), print statements.
Note start/end time (net).

## The bug report (from a colleague)

> "Our internal API uses `RateLimiter(limit=3, window=10)` per API key (practicum2/ex05/rate_limit.py).
> A partner's script got rate-limited this morning. Their script retries once per second when it gets
> blocked. It has now been blocked for over an hour, even though it never sends more than a few
> requests. Restarting our API 'fixes' it. Can you find out what's going on?"

You did not write rate_limit.py. Treat it as unfamiliar code.

## What to deliver

1. **Reproduce** the bug in a test, BEFORE you fix anything: write practicum2/ex05/test_rate_limit.py
   with a test that fails on the current code. Do not use time.sleep: the class accepts a `clock`;
   pass your own fake clock so you control time.
2. **Root cause** in 2-3 sentences (in chat): which line, and why it causes "blocked forever".
3. **Fix** it in rate_limit.py (smallest change that fixes the cause).
4. Your test now passes. Add one more test that proves a normal client (3 requests, wait 10 s,
   3 more) is never blocked.
5. Explain why "restarting the API fixes it".

## Before you start (one line)
How will you make a fake clock that a test can move forward? (What does `clock` need to be?)
