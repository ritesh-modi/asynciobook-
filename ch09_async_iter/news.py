"""
Chapter 9 version of news.py: streaming with an async generator.

The fetcher (`fetch_all`) is an async generator that yields each
(url, result) tuple in completion order, using asyncio.as_completed
internally. The main function consumes the stream with `async for`,
printing each result the moment it arrives.

Same wall-clock behavior as Chapter 8 (per-site timeout at 5
seconds, the slow delay/10 site times out and prints its placeholder
last). The difference is the shape of the consumer code: one
`async for` line replaces Chapter 8's manual `as_completed` loop.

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
    "https://httpbin.org/delay/10",   # the slow one; will time out
]

PER_FETCH_TIMEOUT = 5.0


async def fetch_one(session: aiohttp.ClientSession, url: str):
    try:
        async with asyncio.timeout(PER_FETCH_TIMEOUT):
            async with session.get(url) as response:
                return url, f"{response.status}"
    except TimeoutError:
        return url, f"TIMEOUT after {PER_FETCH_TIMEOUT}s"
    except aiohttp.ClientError as exc:
        return url, f"ERROR: {exc.__class__.__name__}"


async def fetch_all(session: aiohttp.ClientSession, urls):
    """Async generator: yields each (url, result) tuple as its fetch returns."""
    coros = [fetch_one(session, url) for url in urls]
    for completed in asyncio.as_completed(coros):
        url, result = await completed
        yield url, result


async def main() -> None:
    start = time.perf_counter()
    async with aiohttp.ClientSession() as session:
        async for url, result in fetch_all(session, SITES):
            elapsed = time.perf_counter() - start
            print(f"[{elapsed:4.1f}s] {url}: {result}")
    total = time.perf_counter() - start
    print(f"Total: {total:.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
