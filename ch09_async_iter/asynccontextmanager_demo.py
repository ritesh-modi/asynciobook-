"""
The @asynccontextmanager demo from section 9.5.

A one-shot async context manager built with the contextlib decorator.
The function is an async generator that yields exactly once; code
before the yield is __aenter__, code after is __aexit__.

Run normally and the output is: opening A / using A / closing A.
Uncomment the `raise` line and the cleanup still runs (the finally
block guarantees it), then the exception propagates.
"""

import asyncio
from contextlib import asynccontextmanager


@asynccontextmanager
async def opened(name: str):
    print(f"opening {name}")
    await asyncio.sleep(0.2)
    try:
        yield name
    finally:
        print(f"closing {name}")
        await asyncio.sleep(0.2)


async def main() -> None:
    async with opened("A") as resource:
        print(f"using {resource}")
        # uncomment to see __aexit__ still runs on exception:
        # raise RuntimeError("body failed")


if __name__ == "__main__":
    asyncio.run(main())
