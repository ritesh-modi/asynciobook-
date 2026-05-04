"""
The contextvars demo from section 10.9.

Three workers share the same logging function and the same child
helper. Each worker sets trace_id to its own name; every log line
(whether from the worker itself or from a helper it calls) sees
that worker's trace_id. Set inside one worker does not leak to the
others.

Output is interleaved by the loop's scheduling but each line carries
the correct trace ID for the worker that produced it.

Requires Python 3.11+ (uses TaskGroup; contextvars itself works on 3.7+).
"""

import asyncio
import contextvars


trace_id = contextvars.ContextVar("trace_id", default="-")


def log(message: str) -> None:
    print(f"[{trace_id.get()}] {message}")


async def child_call() -> None:
    log("inside child")          # sees the parent's trace_id


async def worker(name: str) -> None:
    trace_id.set(name)
    log("starting")
    await asyncio.sleep(0.1)
    log("middle")
    await child_call()
    log("done")


async def main() -> None:
    async with asyncio.TaskGroup() as tg:
        tg.create_task(worker("A"))
        tg.create_task(worker("B"))
        tg.create_task(worker("C"))


if __name__ == "__main__":
    asyncio.run(main())
