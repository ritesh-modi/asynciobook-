"""
Section 6.5 trace: drive a coroutine by hand using coro.send.

No asyncio. No event loop. Just an awaitable, a coroutine, and the
three-rule send() protocol from the chapter. The output prints the
runtime's full conversation so you can see the bookmark go in and
come out at the actual lines of code.

Run with `python3 send_trace.py`. Compare the output to the chapter.
"""


class Wait:
    """The minimum awaitable. yields its label to whoever drives us;
    receives the value the driver sends back."""

    def __init__(self, label: str) -> None:
        self.label = label

    def __await__(self):
        sent = yield self.label
        print(f"  Wait({self.label}) was sent: {sent}")
        return sent  # the value of the `await` expression in the caller


async def example():
    print("before first await")
    a = await Wait("A")
    print(f"between awaits, a = {a}")
    b = await Wait("B")
    print(f"after second await, b = {b}")
    return "done"


def main() -> None:
    coro = example()
    print("yielded:", coro.send(None))      # starts the coroutine
    print("yielded:", coro.send("first"))   # resumes after the first await
    try:
        coro.send("second")                  # resumes after the second await
    except StopIteration as stop:
        print("returned:", stop.value)


if __name__ == "__main__":
    main()
