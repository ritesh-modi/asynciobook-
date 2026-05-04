"""
The producer-consumer demo from section 10.10.

One producer puts items 0..9 onto a queue with maxsize=5. Three
consumers pull items off and "process" them (sleep 0.3s each).
The producer puts None three times at the end as sentinels so the
consumers know to stop.

Output is interleaved by scheduling. The queue's maxsize=5 means
the producer waits at put() when consumers are slow, demonstrating
back-pressure.

Requires Python 3.11+ for TaskGroup.
"""

import asyncio


async def producer(queue: asyncio.Queue, items) -> None:
    for item in items:
        await asyncio.sleep(0.1)         # simulate fetch latency
        await queue.put(item)
        print(f"produced {item}")
    # tell the consumers we are done by putting one sentinel per consumer
    for _ in range(3):
        await queue.put(None)


async def consumer(name: str, queue: asyncio.Queue) -> None:
    while True:
        item = await queue.get()
        if item is None:
            queue.task_done()
            print(f"{name} stopping")
            return
        await asyncio.sleep(0.3)         # simulate processing
        print(f"{name} consumed {item}")
        queue.task_done()


async def main() -> None:
    queue: asyncio.Queue = asyncio.Queue(maxsize=5)
    async with asyncio.TaskGroup() as tg:
        tg.create_task(producer(queue, range(10)))
        for name in ("c1", "c2", "c3"):
            tg.create_task(consumer(name, queue))


if __name__ == "__main__":
    asyncio.run(main())
