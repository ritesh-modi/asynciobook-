"""
Chapter 5 version of news.py: the first real asyncio version, using
aiohttp.ClientSession.

This version is *deliberately serial*. The fetches happen one after
another inside a `for` loop, with `await` placed at every spot the
coroutine has to wait. The wall-clock time is around twelve seconds,
the same as the Chapter 1 blocking version. That is the whole point
of this chapter: `async def` plus `await` does NOT automatically give
you concurrency. The keywords are necessary; they are not sufficient.
Chapter 7 introduces the missing piece (`asyncio.run`, `create_task`,
`gather`) that turns this serial-but-async script into a concurrent
one and collapses twelve seconds back to two.

Run with:

    pip install aiohttp
    python news.py

The script needs Python 3.12 or later because the asyncio shape used
here matches the rest of the book.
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
    """Fetch one URL using an open aiohttp session. The session.get(...)
    call is awaitable: it suspends this coroutine until the response is
    ready, hands control back to the event loop, and resumes here when
    the bytes have arrived."""
    async with session.get(url) as response:
        return f"{url}: {response.status}"


async def main() -> None:
    start = time.perf_counter()
    async with aiohttp.ClientSession() as session:
        for url in SITES:
            result = await fetch_one(session, url)
            print(result)
    elapsed = time.perf_counter() - start
    print(f"Total: {elapsed:.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
