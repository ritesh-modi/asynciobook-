"""
Chapter 11 fixed news.py: the BeautifulSoup parse moved off the loop
with asyncio.to_thread, so the loop is no longer held during the parse.

Run with debug mode on; the slow-callback warning no longer fires
because no Task holds the loop for long.

Install: pip install aiohttp beautifulsoup4

This is a forward-looking preview of Chapter 13; you will meet
asyncio.to_thread properly there.
"""

import asyncio
import time

import aiohttp
from bs4 import BeautifulSoup

SITES = [
    "https://httpbin.org/html",
] * 6


def parse_title(body: str) -> str:
    """The synchronous work, isolated. Runs on a thread, off the loop."""
    soup = BeautifulSoup(body, "html.parser")
    return soup.find("h1").text if soup.find("h1") else "(no title)"


async def fetch_one(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url) as response:
        body = await response.text()
        # fix: push the parse to a thread so the loop stays free
        title = await asyncio.to_thread(parse_title, body)
        return f"{url}: {title}"


async def main() -> None:
    asyncio.get_running_loop().slow_callback_duration = 0.005

    start = time.perf_counter()
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(
            *(fetch_one(session, url) for url in SITES)
        )
        for r in results:
            print(r)
    elapsed = time.perf_counter() - start
    print(f"Total: {elapsed:.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main(), debug=True)
