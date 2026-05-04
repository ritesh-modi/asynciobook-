"""
Chapter 6 instrumented version of news.py.

Same script as Chapter 5 (six URLs fetched serially with aiohttp under
asyncio.run), with three log lines around every await so the bookmark
becomes visible at the actual lines of code.

Read the output top to bottom; each fetcher prints START, "about to
await session.get", "resumed from session.get", "about to await
response.read", "resumed from response.read", END. Between the "about
to" and "resumed" lines the coroutine was off the CPU and the loop
was sleeping in selector.select waiting for the kernel to report the
socket ready.

Because main() drives the fetchers serially via `for url in SITES:
await fetch_one(...)`, there is no interleaving between fetchers.
That changes in Chapter 7 when gather puts all six on the loop at
once.

Install aiohttp first: `pip install aiohttp`.
"""

import asyncio
import logging
import time

import aiohttp

logging.basicConfig(level=logging.WARNING, format="%(message)s")
log = logging.getLogger("trace")
log.setLevel(logging.INFO)  # only our trace lines print; asyncio/aiohttp stay quiet

SITES = [
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/3",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
]


async def fetch_one(session: aiohttp.ClientSession, url: str) -> str:
    log.info(f"START fetch_one({url})")
    log.info(f"  about to await session.get({url})")
    async with session.get(url) as response:
        log.info(f"  resumed from session.get({url})")
        log.info(f"  about to await response.read()")
        body = await response.read()
        log.info(f"  resumed from response.read(), {len(body)} bytes")
    log.info(f"END fetch_one({url})")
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
    asyncio.run(main(), debug=True)
