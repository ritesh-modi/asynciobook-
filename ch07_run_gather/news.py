"""
Chapter 7 version of news.py: the fast one.

Six URLs fetched concurrently on a single thread using asyncio.gather.
Wall-clock cost is the latency of the slowest single fetch (about
two seconds), not the sum of the six (twelve seconds).

The change from Chapter 5 is small. The fetcher and the session were
already async. The for-loop that awaited each fetch one at a time
is gone; in its place, asyncio.gather schedules every fetch on the
loop concurrently and waits for all of them to finish.

Install aiohttp first: `pip install aiohttp`.
"""

import asyncio
import time

import aiohttp

SITES = [
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/3",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
]


async def fetch_one(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url) as response:
        return f"{url}: {response.status}"


async def main() -> None:
    start = time.perf_counter()
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(
            *(fetch_one(session, url) for url in SITES)
        )
        for result in results:
            print(result)
    elapsed = time.perf_counter() - start
    print(f"Total: {elapsed:.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
