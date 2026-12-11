import pytest
from practicum2.ex05.rate_limit import RateLimiter


class FakeClock:
    def __init__(self, time=15.0):
        self.time = time

    def advance(self, seconds=1.0):
        self.time += seconds

    def __call__(self) -> float:
        return self.time


@pytest.fixture
def setup():
    fake = FakeClock()
    limiter = RateLimiter(limit=3, window=10, clock=fake)
    api = "fake_API"
    return limiter, fake, api


def test_allows_three_requests(setup):
    limiter, fake, api = setup

    assert limiter.allow(api) is True
    assert limiter.allow(api) is True
    assert limiter.allow(api) is True


def test_blocks_fourth_request(setup):
    limiter, fake, api = setup

    for _ in range(3):
        assert limiter.allow(api) is True

    assert limiter.allow(api) is False


def test_remaining_requests(setup):
    limiter, fake, api = setup

    assert limiter.remaining(api) == 3

    limiter.allow(api)
    assert limiter.remaining(api) == 2

    limiter.allow(api)
    assert limiter.remaining(api) == 1

    limiter.allow(api)
    assert limiter.remaining(api) == 0


def test_window_expiration(setup):
    limiter, fake, api = setup

    for _ in range(3):
        limiter.allow(api)

    assert limiter.allow(api) is False

    fake.advance(10.0)

    assert limiter.allow(api) is True
    assert limiter.remaining(api) == 2


def test_request_before_expiration(setup):
    limiter, fake, api = setup

    for _ in range(3):
        limiter.allow(api)

    fake.advance(9.0)

    assert limiter.allow(api) is False

    fake.advance(1.0)

    assert limiter.allow(api) is True


def test_independent_api_keys(setup):
    limiter, fake, api = setup

    for _ in range(3):
        limiter.allow(api)

    assert limiter.allow(api) is False

    assert limiter.allow("another_API") is True
    assert limiter.remaining("another_API") == 2


def test_repeated_requests_after_expiration(setup):
    limiter, fake, api = setup

    for _ in range(3):
        assert limiter.allow(api) is True

    assert limiter.allow(api) is False

    fake.advance(10.0)

    for _ in range(3):
        assert limiter.allow(api) is True

    assert limiter.allow(api) is False

def test_recovery_after_continuous_retries():
    fake = FakeClock(15.0)
    limiter = RateLimiter(limit=3, window=10, clock=fake)
    api = "fake_API"

    # 1. Exhaust the rate limit
    for _ in range(3):
        assert limiter.allow(api) is True

    assert limiter.allow(api) is False

    # 2. Keep retrying every second for 15 seconds
    allowed_list = []
    for _ in range(15):
        fake.advance(1.0)
        allowed_list.append(limiter.allow(api))

    # 3. Assert that the client gets through at some point
    assert any(allowed_list) is True
