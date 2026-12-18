# INC-2291: live mode unavailable since Tuesday, "Go live" button missing

| | |
|---|---|
| Reported by | Pilot operations (client side), Wed 16 Dec 2026, 09:40 CET |
| Service | atlas-pilot API, one container, one process |
| Component (suspected) | `practicum2/phase1/bug/admission.py` (adapted from `backend/access.py` for the pilot) |
| Severity | P2: pilot users cannot ask live questions; the stored demo conversations still work |

## Symptom

- Since Tuesday morning the "Go live" button is hidden for every pilot user.
- Two users with a saved invite code call the API directly from a notebook. Since Tuesday they get HTTP 503 with
  `{"code": "daily_cap", "message": "The daily budget for live questions is used up. Live mode is back tomorrow; ..."}`.
  It did not come back "tomorrow", nor the day after.
- The provider console shows almost no spend on Tuesday 15 Dec and Wednesday 16 Dec.

## Timeline (CET; UTC is CET minus 1 hour)

| When | What |
|---|---|
| Mon 14 Dec 16:00 | Workshop with 12 pilot users starts; heavy live use. |
| Mon 14 Dec 17:52 | First 503 `daily_cap` responses. Expected: the cap is $2.00 per day, and the workshop used it up. |
| Tue 15 Dec 08:30 | Users report that "Go live" is missing. |
| Tue 15 Dec 11:00 | `GET /api/health` returns `{"status": "ok", "day": "2026-12-14", "spent_usd": 2.0113, "live": false}` |
| Tue 15 Dec 15:20 | Staging container restarted for an unrelated config change. Live mode works on staging afterwards. |
| Wed 16 Dec 09:10 | Production `GET /api/health` returns the same body as on Tuesday 11:00. |

`/api/health` serves `Admission.snapshot()`. The frontend shows "Go live" only when `live` is true.

## Configuration (unchanged since go-live)

`Admission(codes, per_min=5, per_day=50, cap_usd=2.0)`, with the real clock (`time.time`).

## What was tried

- API key and provider account checked: valid, no account-level limit or billing problem.
- Configuration checked: values above, unchanged.
- The module's unit tests were run on the deployed commit: all 8 pass
  (`python -m pytest practicum2/phase1/bug/test_admission.py -q`).
- Production was deliberately NOT restarted, to keep the state for diagnosis.

## Ask

1. Root cause, in two or three sentences, with the line(s) involved.
2. A fix, with a regression test that fails on the current code and passes on the fix.
3. Is a restart a safe workaround tonight, and will this happen again after the fix?
