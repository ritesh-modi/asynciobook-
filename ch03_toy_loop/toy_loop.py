"""
The standalone teaching version of the toy loop. Same engine as
news.py, but with a generic fake_fetch(name, latency) instead of the
news-py URL list, so the chapter's first run-it-yourself output block
matches a file you can actually run.

Run with `python3 toy_loop.py`; expect "Total: 3.0 seconds" with
site_4 (the 1-second fake) finishing first and site_3 (the 3-second
fake) finishing last.
"""

import time


def fake_fetch(name: str, latency: float):
    print(f"{name}: request sent")
    yield time.time() + latency
    print(f"{name}: response received")


def run(jobs) -> None:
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
    jobs = [
        fake_fetch("site_1", 2.0),
        fake_fetch("site_2", 2.0),
        fake_fetch("site_3", 3.0),
        fake_fetch("site_4", 1.0),
        fake_fetch("site_5", 2.0),
        fake_fetch("site_6", 2.0),
    ]
    run(jobs)
    print(f"Total: {time.time() - start:.1f} seconds")


if __name__ == "__main__":
    main()
