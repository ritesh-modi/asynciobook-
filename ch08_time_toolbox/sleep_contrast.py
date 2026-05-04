"""
The sleep-contrast demo from section 8.1.

Run as `python sleep_contrast.py async` to see the asyncio.sleep version
finish in roughly 3 seconds (the longest sleep). Run as
`python sleep_contrast.py sync` to see the time.sleep version finish
in 6 seconds (the sum of the sleeps), because time.sleep blocks the
loop and the three coroutines run sequentially.

Same gather, same delays, two very different wall-clock costs.
"""

import asyncio
import sys
import time


async def say_async(name: str, delay: float) -> None:
    await asyncio.sleep(delay)
    print(f"{name} after {delay}s")


async def say_sync(name: str, delay: float) -> None:
    time.sleep(delay)         # the bug: blocks the loop
    print(f"{name} after {delay}s")


async def run_async() -> None:
    await asyncio.gather(
        say_async("A", 1),
        say_async("B", 2),
        say_async("C", 3),
    )


async def run_sync() -> None:
    await asyncio.gather(
        say_sync("A", 1),
        say_sync("B", 2),
        say_sync("C", 3),
    )


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "async"
    start = time.perf_counter()
    if mode == "sync":
        asyncio.run(run_sync())
    else:
        asyncio.run(run_async())
    print(f"Total: {time.perf_counter() - start:.1f} seconds")


if __name__ == "__main__":
    main()
