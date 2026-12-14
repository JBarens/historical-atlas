import asyncio
from dataclasses import dataclass

@dataclass
class BatchResult:
    results: dict[str, str]
    errors: dict[str, str]

async def run_batch(ids, fetch, max_concurrency=5, timeout=2.0):
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be at least 1")
    if timeout <= 0:
        raise ValueError("timeout must be positive")

    semaphore = asyncio.Semaphore(max_concurrency)
    r = BatchResult(results={}, errors={})

    async def worker(item_id):
        async with semaphore:
            try:
                result = await asyncio.wait_for(
                    fetch(item_id),
                    timeout=timeout
                )
                return item_id, result, None

            except asyncio.TimeoutError:
                return item_id, None, "timeout"

            except Exception as e:
                return item_id, None, type(e).__name__

    tasks = [worker(item_id) for item_id in ids]
    outcomes = await asyncio.gather(*tasks)

    for item_id, result, error in outcomes:
        if error is None:
            r.results[item_id] = result
        else:
            r.errors[item_id] = error

    return r
