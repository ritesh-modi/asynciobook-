"""
The TaskGroup-with-cancellation demo from section 10.2.

Three children scheduled concurrently. B raises RuntimeError at
2 seconds (no print, just the exception); the TaskGroup cancels C
(which had not yet completed) and the parent catches the resulting
ExceptionGroup with except*.

Output:
  A done       (at 1s, A finishes normally)
  C cancelled  (at 2s, after B's raise triggers the group cancel)
  caught: B failed

Requires Python 3.11+.
"""

import asyncio


async def slow(name: str, delay: float, fail: bool = False) -> str:
    try:
        await asyncio.sleep(delay)
        if fail:
            raise RuntimeError(f"{name} failed")
        print(f"{name} done")
        return name
    except asyncio.CancelledError:
        print(f"{name} cancelled")
        raise


async def main() -> None:
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(slow("A", 1))
            tg.create_task(slow("B", 2, fail=True))
            tg.create_task(slow("C", 5))
    except* RuntimeError as eg:
        for exc in eg.exceptions:
            print(f"caught: {exc}")


if __name__ == "__main__":
    asyncio.run(main())
