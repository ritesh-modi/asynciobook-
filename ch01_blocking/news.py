"""
Chapter 1 version of news.py: the slowest possible correct implementation.

Six URLs fetched one at a time using the requests library. The script is
correct; it is also a demonstration of the felt problem the rest of this
book solves. Run it; it will freeze for roughly twelve seconds.

We use httpbin.org/delay/N here because real news sites have variable
latency that makes the timing lesson harder to see. httpbin.org returns
after exactly N seconds. Substitute real URLs once you understand the
pattern; the lesson does not change.
"""

import requests
import time

SITES = [
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/3",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/delay/2",
]


def fetch_one(url: str) -> str:
    """Fetch one URL synchronously. Blocks until the response arrives."""
    response = requests.get(url, timeout=10)
    return f"{url}: {response.status_code}"


def main() -> None:
    start = time.perf_counter()
    for url in SITES:
        print(fetch_one(url))
    elapsed = time.perf_counter() - start
    print(f"Total: {elapsed:.1f} seconds")


if __name__ == "__main__":
    main()
