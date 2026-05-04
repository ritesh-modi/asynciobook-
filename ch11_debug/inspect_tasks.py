"""
The asyncio.all_tasks() + task.get_stack() snapshot demo from
section 11.5.

Three Tasks are scheduled with different sleep durations. After a
brief delay so they all settle into their await points, the script
walks asyncio.all_tasks() and prints each Task's name, state, and
current paused location.

Useful pattern in real code: register a SIGUSR1 signal handler that
runs this kind of snapshot, so `kill -USR1 $PID` dumps the state of
a stuck program to the log.
"""

import asyncio


async def slow_a():
    await asyncio.sleep(10)


async def slow_b():
    await asyncio.sleep(20)


async def slow_c():
    async with asyncio.timeout(30):
        await asyncio.sleep(5)
        await asyncio.sleep(5)


async def main() -> None:
    asyncio.create_task(slow_a(), name="a")
    asyncio.create_task(slow_b(), name="b")
    asyncio.create_task(slow_c(), name="c")

    # let them get going
    await asyncio.sleep(0.1)

    # snapshot everything except the main task itself
    current = asyncio.current_task()
    for task in asyncio.all_tasks():
        if task is current:
            continue
        state = "done" if task.done() else "pending"
        print(f"\n=== Task {task.get_name()} ({state}) ===")
        for frame in task.get_stack():
            print(f"  {frame.f_code.co_filename}:{frame.f_lineno} in {frame.f_code.co_name}")

    # cancel them so the script exits cleanly
    for task in asyncio.all_tasks():
        if task is not current:
            task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
