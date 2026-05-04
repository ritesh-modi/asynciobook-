"""
The two-coroutine demonstration from section 7.3.

Same two coroutines, run two ways: sequentially with await, then
concurrently with create_task. The first run takes 4 seconds; the
second takes 2.

Use this script (or the code in section 7.3) to make the wall-clock
difference between sequential and concurrent visceral. The
"starting at" times in the output show that the concurrent version
starts both coroutines at time zero, while the sequential version
starts the second one only after the first finishes.
"""

import asyncio
import time

start = 0.0


async def slow(name: str, seconds: int) -> str:
    print(f"{name}: starting at {time.time() - start:.1f}s")
    await asyncio.sleep(seconds)
    print(f"{name}: done at {time.time() - start:.1f}s")
    return name


async def sequential():
    a = await slow("A", 2)
    b = await slow("B", 2)
    return [a, b]


async def concurrent():
    task_a = asyncio.create_task(slow("A", 2))
    task_b = asyncio.create_task(slow("B", 2))
    a = await task_a
    b = await task_b
    return [a, b]


def main() -> None:
    global start

    start = time.time()
    print("--- sequential ---")
    asyncio.run(sequential())
    print(f"sequential total: {time.time() - start:.1f}s\n")

    start = time.time()
    print("--- concurrent ---")
    asyncio.run(concurrent())
    print(f"concurrent total: {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
