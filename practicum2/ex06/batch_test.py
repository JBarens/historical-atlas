import asyncio
import time
import pytest

from practicum2.ex06.batch import run_batch


@pytest.mark.asyncio
async def test_execution_time():
    async def fetch(id):
        await asyncio.sleep(0.2)
        return id

    start = time.perf_counter()

    r = await run_batch(
        range(20), fetch, max_concurrency=5
    )

    elapsed = time.perf_counter() - start

    assert 0.8 <= elapsed < 1.2
    assert len(r.results) == 20
    assert r.errors == {}


@pytest.mark.asyncio
async def test_max_concurrency():
    running = 0
    maximum = 0

    async def fetch(id):
        nonlocal running, maximum

        running += 1
        maximum = max(maximum, running)

        try:
            await asyncio.sleep(0.1)
            return id
        finally:
            running -= 1

    r = await run_batch(
        range(20), fetch, max_concurrency=5
    )

    assert maximum <= 5
    assert maximum == 5
    assert len(r.results) == 20
    assert r.errors == {}


@pytest.mark.asyncio
async def test_timeout():
    async def fetch(id):
        if id == 2:
            await asyncio.sleep(1.0)
        return id

    r = await run_batch(
        [1, 2, 3], fetch, timeout=0.1
    )

    assert r.errors[2] == "timeout"
    assert r.results == {1: 1, 3: 3}


@pytest.mark.asyncio
async def test_value_error():
    async def fetch(id):
        if id == 2:
            raise ValueError("Invalid ID")
        return id

    r = await run_batch(
        [1, 2, 3], fetch
    )

    assert 'ValueError' == r.errors[2]
    assert r.results == {1: 1, 3: 3}
    assert set(r.results) | set(r.errors) == {1, 2, 3}
    assert set(r.results).isdisjoint(r.errors)
