"""
The as_completed demo from section 8.6.

Three coroutines with delays of 3, 1, and 2 seconds, processed in
completion order via asyncio.as_completed. The output prints in the
order results arrive (B, C, A), not the input order (A, B, C).

Total wall-clock cost is 3 seconds, the longest delay.
"""

import asyncio


async def slow(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return name


async def main() -> None:
    coros = [slow("A", 3), slow("B", 1), slow("C", 2)]
    for next_done in asyncio.as_completed(coros):
        result = await next_done
        print(f"got: {result}")


if __name__ == "__main__":
    asyncio.run(main())
