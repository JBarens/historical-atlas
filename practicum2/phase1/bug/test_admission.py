"""Unit tests for admission.py (pilot deployment). Run from the repo root:

    python -m pytest practicum2/phase1/bug/test_admission.py -q
"""
import hashlib
from datetime import datetime, timezone

import pytest

from .admission import Admission, Denied

CODE = "pilot-code-1"
CODES = {hashlib.sha256(CODE.encode()).hexdigest(): "pilot"}
MONDAY_10_UTC = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc).timestamp()
DAY_S = 24 * 3600


class FakeClock:
    """Callable clock the test moves by hand: no sleeping, no dependence on the real date."""

    def __init__(self, t):
        self.t = t

    def __call__(self):
        return self.t

    def advance(self, seconds):
        self.t += seconds


@pytest.fixture
def clock():
    return FakeClock(MONDAY_10_UTC)


def make(clock, **kw):
    return Admission(CODES, clock=clock, **kw)


def test_missing_code_is_401(clock):
    with pytest.raises(Denied) as e:
        make(clock).admit(None)
    assert e.value.status == 401 and e.value.code == "invite_required"


def test_unknown_code_is_401(clock):
    with pytest.raises(Denied) as e:
        make(clock).admit("not-a-code")
    assert e.value.status == 401 and e.value.code == "invite_invalid"


def test_valid_code_returns_label(clock):
    assert make(clock).admit(CODE) == "pilot"


def test_per_minute_limit_then_window_slides(clock):
    adm = make(clock, per_min=2)
    adm.admit(CODE)
    adm.admit(CODE)
    with pytest.raises(Denied) as e:
        adm.admit(CODE)
    assert e.value.status == 429 and e.value.code == "rate_minute"
    clock.advance(60)
    assert adm.admit(CODE) == "pilot"


def test_per_day_limit_resets_on_next_utc_day(clock):
    adm = make(clock, per_min=100, per_day=2)
    adm.admit(CODE)
    adm.admit(CODE)
    with pytest.raises(Denied) as e:
        adm.admit(CODE)
    assert e.value.status == 429 and e.value.code == "rate_day"
    clock.advance(DAY_S)
    assert adm.admit(CODE) == "pilot"


def test_spend_cap_blocks_with_503(clock):
    adm = make(clock, cap_usd=2.0)
    adm.admit(CODE)
    adm.record_cost(2.0)
    with pytest.raises(Denied) as e:
        adm.admit(CODE)
    assert e.value.status == 503 and e.value.code == "daily_cap"


def test_spend_is_counted_per_day(clock):
    adm = make(clock, cap_usd=2.0)
    adm.record_cost(1.5)
    assert adm.spent_today() == pytest.approx(1.5)
    clock.advance(DAY_S)
    adm.record_cost(0.25)
    assert adm.spent_today() == pytest.approx(0.25)


def test_snapshot_reports_live_until_cap(clock):
    adm = make(clock, cap_usd=1.0)
    assert adm.snapshot()["live"] is True
    adm.record_cost(1.0)
    snap = adm.snapshot()
    assert snap["live"] is False and snap["spent_usd"] == pytest.approx(1.0)
