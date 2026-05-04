"""
Deliberately broken test, kept in the chapter folder so the reader can
see what `asyncio_mode = strict` actually catches.

Run it from this folder:

    pytest -v test_silent_bug.py

With `asyncio_mode = strict` in pytest.ini, the collection step fails:
the test is not reported as passed, the runner tells you exactly where
to put the missing decorator, and you cannot ship a green silently-broken
test by mistake.

Do NOT add @pytest.mark.asyncio or `await`. The whole point of this file
is that the runner refuses to run it as written. If you fix the bug, the
file is no longer demonstrating anything.
"""

import asyncio

import news


def test_silent():
    """A def test (not async) that calls an async function without
    awaiting it. The function returns a coroutine object the test then
    discards. With strict mode in pytest.ini, this fails collection
    instead of passing silently."""
    session = object()  # not even a real session; nothing runs
    semaphore = asyncio.Semaphore(1)
    news.fetch_one(session, semaphore, "https://example.com/silent")
