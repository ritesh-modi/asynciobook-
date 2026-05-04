"""
Chapter 3 version of news.py: the toy event loop.

No requests, no asyncio. Just a list of (wake_at, generator) pairs and
a while loop that picks the soonest-due one, sleeps until its wake
time, and advances the generator one step.

The "fetcher" is a generator that prints "sent", yields the time at
which it would like to be resumed (now + latency), then prints "got"
when the loop wakes it. Real network I/O lands in Chapter 5; this
chapter is about the *shape* of the loop, not the speed.

Six fakes scheduled together with latencies of 1 to 3 seconds finish
in roughly 3 seconds, the cost of the slowest single fetch. Same
shape as the threaded version of Chapter 2 and the asyncio version of
Chapter 7. What changes between now and Chapter 7 is the
implementation underneath, not the shape.
"""

import time

SITES = [
    ("https://httpbin.org/delay/2", 2.0),
    ("https://httpbin.org/delay/2", 2.0),
    ("https://httpbin.org/delay/3", 3.0),
    ("https://httpbin.org/delay/1", 1.0),
    ("https://httpbin.org/delay/2", 2.0),
    ("https://httpbin.org/delay/2", 2.0),
]


def fetch_one(url: str, latency: float):
    """Pretend to fetch a URL by yielding control until the
    'response' would have arrived. The yield is the wait."""
    print(f"sent: {url}")
    yield time.time() + latency
    print(f"got:  {url}: 200")


def run(jobs) -> None:
    """The toy event loop. A handful of lines, no asyncio."""
    waiting = [(time.time(), gen) for gen in jobs]
    while waiting:
        waiting.sort(key=lambda item: item[0])
        wake_at, gen = waiting.pop(0)
        delay = wake_at - time.time()
        if delay > 0:
            time.sleep(delay)
        try:
            next_wake = next(gen)
            waiting.append((next_wake, gen))
        except StopIteration:
            pass


def main() -> None:
    start = time.time()
    jobs = [fetch_one(url, latency) for url, latency in SITES]
    run(jobs)
    print(f"Total: {time.time() - start:.1f} seconds")


if __name__ == "__main__":
    main()
