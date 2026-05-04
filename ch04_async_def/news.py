"""
Chapter 4 version of news.py: the toy loop now drives `async def`
coroutines instead of generators.

The shape from Chapter 3 is unchanged. A list of jobs, sorted by
wake-time, picked off in order. Only two things are different here:

  1. The fetcher is now an `async def` coroutine, not a generator.
  2. The loop calls `coro.send(None)` to advance, instead of `next(gen)`.

To make `async def` and `await` work without an asyncio import, we
write a four-line bridge: a generator function with the
`@types.coroutine` decorator on it. The decorator is the standard
library's official way of marking a generator as awaitable. Once we
are using asyncio (Chapter 7 onward), this bridge disappears and we
use `asyncio.sleep` directly.
"""

import time
import types


@types.coroutine
def sleep_until(wake_at: float):
    """Pause the awaiting coroutine until wake_at, by handing the
    wake-time out to whoever is driving the coroutine. The
    @types.coroutine decorator turns this generator function into
    an awaitable; without it, `await sleep_until(...)` would raise
    a TypeError."""
    yield wake_at


SITES = [
    ("https://httpbin.org/delay/2", 2.0),
    ("https://httpbin.org/delay/2", 2.0),
    ("https://httpbin.org/delay/3", 3.0),
    ("https://httpbin.org/delay/1", 1.0),
    ("https://httpbin.org/delay/2", 2.0),
    ("https://httpbin.org/delay/2", 2.0),
]


async def fetch_one(url: str, latency: float) -> None:
    """Pretend to fetch a URL by awaiting a wake-time. The await is
    the wait; real network I/O lands in Chapter 5."""
    print(f"sent: {url}")
    await sleep_until(time.time() + latency)
    print(f"got:  {url}: 200")


def run(coros) -> None:
    """The toy loop, unchanged from Chapter 3 except for two characters:
    `next(gen)` is now `coro.send(None)`. Everything else is identical."""
    waiting = [(time.time(), coro) for coro in coros]
    while waiting:
        waiting.sort(key=lambda item: item[0])
        wake_at, coro = waiting.pop(0)
        delay = wake_at - time.time()
        if delay > 0:
            time.sleep(delay)
        try:
            next_wake = coro.send(None)
            waiting.append((next_wake, coro))
        except StopIteration:
            pass


def main() -> None:
    start = time.time()
    coros = [fetch_one(url, latency) for url, latency in SITES]
    run(coros)
    print(f"Total: {time.time() - start:.1f} seconds")


if __name__ == "__main__":
    main()
