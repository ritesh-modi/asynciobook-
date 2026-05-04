"""
Chapter 8 version of news.py: per-site timeouts and streaming results.

Each fetch is wrapped in asyncio.timeout(5), so a slow site cannot
hold up the batch. The script switches from gather to as_completed,
so each headline prints the moment its fetch returns.

The SITES list deliberately includes one URL that takes 10 seconds
to demonstrate the timeout. With the 5-second timeout, that site
fails at exactly 5 seconds with a placeholder message, and the rest
of the batch finishes normally.

Run it and read the timestamps in the output. Fast sites print first,
slow sites print later, the timed-out site prints last with its
placeholder. Total wall-clock cost is the timeout (5 seconds), not
the latency of the slowest site (10 seconds).

Install aiohttp first: `pip install aiohttp`.
"""

import asyncio
import time

import aiohttp

SITES = [
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/3",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/10",  # the slow one; will time out
]

PER_FETCH_TIMEOUT = 5  # seconds


async def fetch_one(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url) as response:
        return f"{url}: {response.status}"


async def fetch_with_timeout(session: aiohttp.ClientSession, url: str) -> str:
    try:
        async with asyncio.timeout(PER_FETCH_TIMEOUT):
            return await fetch_one(session, url)
    except TimeoutError:
        return f"{url}: TIMEOUT after {PER_FETCH_TIMEOUT}s"


async def main() -> None:
    start = time.perf_counter()
    async with aiohttp.ClientSession() as session:
        coros = [fetch_with_timeout(session, url) for url in SITES]
        for next_done in asyncio.as_completed(coros):
            result = await next_done
            elapsed = time.perf_counter() - start
            print(f"[{elapsed:.1f}s] {result}")
    total = time.perf_counter() - start
    print(f"Total: {total:.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
