"""
Chapter 2 version of news.py: the threaded implementation.

The same six URLs as Chapter 1, fetched concurrently by a pool of OS
threads. ThreadPoolExecutor hands each URL to a worker thread; each
worker calls requests.get and waits for the response on its own thread,
which lets the other workers do their own waiting at the same time.

Six fetches that took twelve seconds serially now finish in roughly
the time of the slowest single fetch: about three seconds. The CPU is
not faster. The threads are just less idle.

This works because requests.get spends almost all of its time inside a
network syscall, and the GIL is released during that syscall. While
one thread waits, another thread can hold the GIL and run Python
bytecode, including the bytecode that calls requests.get on a different
URL.

Same SITES list as Chapter 1 so you can compare the wall-clock times
directly.
"""

import time
from concurrent.futures import ThreadPoolExecutor

import requests

SITES = [
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/3",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
]


def fetch_one(url: str) -> str:
    """Fetch one URL synchronously. Blocks the calling thread until the
    response arrives. Identical to the Chapter 1 version; the only thing
    that changes is who calls it and how many of those calls run at once."""
    response = requests.get(url, timeout=10)
    return f"{url}: {response.status_code}"


def main() -> None:
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=6) as pool:
        for result in pool.map(fetch_one, SITES):
            print(result)
    elapsed = time.perf_counter() - start
    print(f"Total: {elapsed:.1f} seconds")


if __name__ == "__main__":
    main()
