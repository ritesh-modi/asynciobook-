"""
Chapter 11 broken news.py: a synchronous BeautifulSoup parse inside
the async fetcher freezes the loop on every fetch.

Run this with debug mode on to see the slow-callback warning:
  $ python news_broken.py
The script also lowers the slow-callback threshold to 5 ms so the
warning fires reliably even for small parses.

Install: pip install aiohttp beautifulsoup4

The fix (Chapter 13): wrap the parse in asyncio.to_thread.
The lesson of this chapter: recognize the shape and find the line.
"""

import asyncio
import time

import aiohttp
from bs4 import BeautifulSoup

SITES = [
    "https://httpbin.org/html",
] * 6   # six fetches of the same fixture page


async def fetch_one(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url) as response:
        body = await response.text()
        # the bug: synchronous parse inside an async function blocks the loop
        soup = BeautifulSoup(body, "html.parser")
        title = soup.find("h1").text if soup.find("h1") else "(no title)"
        return f"{url}: {title}"


async def main() -> None:
    # lower the slow-callback threshold so even small parses warn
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
