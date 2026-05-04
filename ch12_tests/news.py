"""
Chapter 12 version of news.py: the Chapter 10 fetcher, with two small
changes for testability.

Change 1: the orchestration that lived inside `main()` is pulled out
into a `fetch_all(urls, max_concurrent, timeout_seconds)` function. We
test the orchestrator, not the I/O entry point.

Change 2: the per-fetch timeout is a parameter, not a hardcoded `5`.
Tests pass a small value (`timeout_seconds=0.1`) so the suite runs in
under a second.

Both changes are real testability concerns. Code that hardcodes its
constants is harder to test than code that takes them as parameters,
and code that ties orchestration to a `__main__` block is harder to
test than code that exposes the orchestration as a function. Chapter 12
makes the changes; the lesson generalizes.

Requires Python 3.11+ for `asyncio.TaskGroup` and `asyncio.timeout`.
Install aiohttp first: `pip install aiohttp pytest pytest-asyncio`.
"""

import asyncio
import time

import aiohttp


async def fetch_one(
    session: aiohttp.ClientSession,
    semaphore: asyncio.Semaphore,
    url: str,
    timeout_seconds: float = 5.0,
):
    """Fetch one URL through the session, gated by the semaphore.

    Returns ``(url, status_code)`` on success.
    Returns ``(url, "FAILED: <ExceptionClassName>")`` on timeout or
    HTTP-level failure. Other exceptions propagate.
    """
    async with semaphore:
        try:
            async with asyncio.timeout(timeout_seconds):
                async with session.get(url) as response:
                    return url, response.status
        except (TimeoutError, aiohttp.ClientError) as exc:
            return url, f"FAILED: {exc.__class__.__name__}"


async def fetch_all(
    urls: list[str],
    max_concurrent: int = 10,
    timeout_seconds: float = 5.0,
) -> list[tuple]:
    """Fetch every URL concurrently, capped at ``max_concurrent`` in
    flight at once. Uses TaskGroup, so if any fetch raises something
    other than the timeout/HTTP errors caught above, the whole batch
    is cancelled and an ExceptionGroup propagates.

    Results are returned in input order.
    """
    semaphore = asyncio.Semaphore(max_concurrent)
    async with aiohttp.ClientSession() as session:
        async with asyncio.TaskGroup() as tg:
            tasks = [
                tg.create_task(
                    fetch_one(session, semaphore, url, timeout_seconds)
                )
                for url in urls
            ]
    return [t.result() for t in tasks]


async def main() -> None:
    num_sites = 50
    sites = [f"https://httpbin.org/delay/{(i % 3) + 1}" for i in range(num_sites)]

    start = time.perf_counter()
    results = await fetch_all(sites, max_concurrent=10, timeout_seconds=5.0)
    elapsed = time.perf_counter() - start
    successes = sum(1 for _, status in results if status == 200)
    print(f"{successes}/{num_sites} ok in {elapsed:.1f}s")


if __name__ == "__main__":
    asyncio.run(main())
