"""
Chapter 10 version of news.py: TaskGroup + Semaphore.

Fifty URLs fetched concurrently with a Semaphore capping in-flight
requests at ten. TaskGroup supervises the children: if any one
fails fatally (not the per-site timeout, which is caught), the rest
are cancelled cleanly and an ExceptionGroup propagates.

Wall-clock cost is roughly (NUM_SITES / MAX_CONCURRENT) * average_latency,
which for these settings (50 sites, cap 10, ~2-second average) lands
near 10 seconds.

Install aiohttp first: `pip install aiohttp`.

Requires Python 3.11+ for asyncio.TaskGroup and asyncio.timeout.
"""

import asyncio
import time

import aiohttp

NUM_SITES = 50
MAX_CONCURRENT = 10

# Mix of latencies: each entry is a delay of 1, 2, or 3 seconds.
SITES = [f"https://httpbin.org/delay/{(i % 3) + 1}" for i in range(NUM_SITES)]


async def fetch_one(session, semaphore, url):
    async with semaphore:
        try:
            async with asyncio.timeout(5):
                async with session.get(url) as response:
                    return url, response.status
        except (TimeoutError, aiohttp.ClientError) as exc:
            return url, f"FAILED: {exc.__class__.__name__}"


async def main() -> None:
    start = time.perf_counter()
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    async with aiohttp.ClientSession() as session:
        async with asyncio.TaskGroup() as tg:
            tasks = [
                tg.create_task(fetch_one(session, semaphore, url))
                for url in SITES
            ]
    results = [t.result() for t in tasks]
    elapsed = time.perf_counter() - start
    successes = sum(1 for _, status in results if status == 200)
    print(
        f"{successes}/{NUM_SITES} ok in {elapsed:.1f}s "
        f"(cap {MAX_CONCURRENT} concurrent)"
    )


if __name__ == "__main__":
    asyncio.run(main())
