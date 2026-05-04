"""
Chapter 9 version of news.py: streaming results with async iteration.

The Chapter 8 version used `as_completed` to print results in completion
order from inside `main`. This version pushes that pattern into its own
async generator so `main` can iterate with a clean `async for` loop. The
fetcher yields one `(url, result)` tuple per completed fetch, in
completion order, as each one finishes.

The shape of the program is now: a producer that yields results as the
network delivers them, and a consumer that handles each one as it lands.
This is the conveyor belt the chapter describes.

Run with:

    pip install aiohttp
    python news.py

Python 3.11+ recommended for `asyncio.timeout`.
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


async def fetch_one(session: aiohttp.ClientSession, url: str) -> tuple[str, str]:
    """Fetch one URL. Return (url, result) where result is either the
    status string on success or a short error string on failure."""
    try:
        async with asyncio.timeout(PER_FETCH_TIMEOUT):
            async with session.get(url) as response:
                return url, f"{response.status}"
    except TimeoutError:
        return url, f"TIMEOUT after {PER_FETCH_TIMEOUT}s"
    except aiohttp.ClientError as exc:
        return url, f"ERROR: {exc.__class__.__name__}"


async def fetch_all(session: aiohttp.ClientSession, urls: list[str]):
    """Async generator. Yield (url, result) tuples as each fetch
    completes, in completion order rather than input order. The caller
    can iterate with `async for` and react to each result the moment it
    is ready."""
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
