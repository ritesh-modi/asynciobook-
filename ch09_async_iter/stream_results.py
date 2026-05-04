"""
The stream_results demo from section 9.2.

An async generator that wraps asyncio.as_completed and yields each
result the moment its coroutine finishes. The consumer iterates with
`async for` and processes each value in completion order.

Three coroutines with delays of 3, 1, and 2 seconds. Output prints
B, C, A (completion order, not input order).
"""

import asyncio


async def stream_results(coros):
    """Drive coros concurrently; yield each result as it arrives."""
    for next_done in asyncio.as_completed(coros):
        yield await next_done


async def slow(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return name


async def main() -> None:
    coros = [slow("A", 3), slow("B", 1), slow("C", 2)]
    async for result in stream_results(coros):
        print(f"got: {result}")


if __name__ == "__main__":
    asyncio.run(main())
