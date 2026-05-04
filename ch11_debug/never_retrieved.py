"""
The "Task exception was never retrieved" demo from section 11.4.

A Task is created without holding the reference and without awaiting.
The Task raises an exception, runs to "done", and the runtime warns
at garbage-collection time that nobody asked for the exception.

Run with debug mode on to see the warning loud and clear:
  $ python never_retrieved.py
"""

import asyncio


async def will_fail():
    raise ValueError("something broke")


async def main() -> None:
    asyncio.create_task(will_fail())   # bug: nobody awaits this
    await asyncio.sleep(0.1)           # let the failing task run


if __name__ == "__main__":
    asyncio.run(main(), debug=True)
