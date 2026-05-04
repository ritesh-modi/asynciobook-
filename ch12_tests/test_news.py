"""
Tests for news.py. Demonstrates the patterns from Chapter 12:

  - pytest-asyncio with strict mode
  - Mocking aiohttp without standing up a real server
  - Testing cancellation behavior
  - Testing TaskGroup error propagation
  - Testing the semaphore concurrency cap
  - Testing timeout behavior with a small configured timeout

Run with:

    pip install aiohttp pytest pytest-asyncio
    pytest -v
"""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import news


# ---------------------------------------------------------------------------
# Helpers: a small fake aiohttp session.
# ---------------------------------------------------------------------------
#
# aiohttp's session.get(url) returns an object that is an async context
# manager. We mock that shape with a tiny class that yields a response we
# control. Twelve lines of helper, used by every test in this file.


class AsyncCM:
    """Async context manager that yields a fixed value on __aenter__."""

    def __init__(self, value):
        self.value = value

    async def __aenter__(self):
        return self.value

    async def __aexit__(self, *args):
        return None


def fake_session(status: int = 200):
    """Build a fake aiohttp session whose .get() returns a response with
    the given status code. The response itself is a MagicMock; tests can
    further configure it if they need to."""
    response = MagicMock()
    response.status = status
    session = MagicMock()
    session.get = MagicMock(return_value=AsyncCM(response))
    return session


# ---------------------------------------------------------------------------
# Tests for fetch_one: the unit.
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_fetch_one_returns_url_and_status():
    """The happy path: a 200 response yields (url, 200)."""
    session = fake_session(status=200)
    semaphore = asyncio.Semaphore(1)

    result = await news.fetch_one(
        session, semaphore, "https://example.com/1"
    )

    assert result == ("https://example.com/1", 200)


@pytest.mark.asyncio
async def test_fetch_one_returns_status_for_404():
    """A 404 still returns (url, status); fetch_one only treats network
    failures and timeouts as errors, not HTTP status codes."""
    session = fake_session(status=404)
    semaphore = asyncio.Semaphore(1)

    result = await news.fetch_one(
        session, semaphore, "https://example.com/missing"
    )

    assert result == ("https://example.com/missing", 404)


@pytest.mark.asyncio
async def test_fetch_one_times_out_returns_failure_string():
    """A response that takes longer than timeout_seconds yields
    (url, 'FAILED: TimeoutError'). The test makes the response slow by
    putting an asyncio.sleep inside __aenter__ longer than the configured
    timeout."""

    class SlowAsyncCM:
        async def __aenter__(self):
            # 0.5 seconds is plenty more than the 0.05-second timeout
            # below; if the timeout machinery had a bug, this test would
            # block for half a second instead of a full second.
            await asyncio.sleep(0.5)
            return MagicMock(status=200)

        async def __aexit__(self, *args):
            return None

    session = MagicMock()
    session.get = MagicMock(return_value=SlowAsyncCM())
    semaphore = asyncio.Semaphore(1)

    result = await news.fetch_one(
        session,
        semaphore,
        "https://example.com/slow",
        timeout_seconds=0.05,
    )

    assert result[0] == "https://example.com/slow"
    assert "FAILED" in result[1]
    assert "TimeoutError" in result[1]


@pytest.mark.asyncio
async def test_fetch_one_releases_semaphore_on_unhandled_exception():
    """If a non-timeout exception propagates out of fetch_one, the
    `async with semaphore` block must still release the slot. We check
    by acquiring the semaphore with a short timeout after the failure;
    if the slot was not released, the acquire would hang past the
    timeout."""

    class BoomCM:
        async def __aenter__(self):
            raise RuntimeError("boom")

        async def __aexit__(self, *args):
            return None

    session = MagicMock()
    session.get = MagicMock(return_value=BoomCM())
    semaphore = asyncio.Semaphore(1)

    with pytest.raises(RuntimeError):
        await news.fetch_one(
            session, semaphore, "https://example.com/boom"
        )

    # If the semaphore had not been released, this would hang forever.
    await asyncio.wait_for(semaphore.acquire(), timeout=0.5)


# ---------------------------------------------------------------------------
# Tests for fetch_all: the orchestrator.
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_fetch_all_returns_results_in_input_order():
    """fetch_all should preserve input order even though the underlying
    fetches finish in any order. We patch fetch_one to return after a
    URL-dependent delay, then assert the results match the input."""

    async def fake_fetch(session, semaphore, url, timeout_seconds=5.0):
        # Reverse-order delay: URL "0" sleeps longest, URL "9" shortest.
        n = int(url.rsplit("/", 1)[-1])
        await asyncio.sleep(0.001 * (10 - n))
        return url, 200

    urls = [f"https://example.com/{i}" for i in range(10)]

    with patch.object(news, "fetch_one", fake_fetch):
        results = await news.fetch_all(urls, max_concurrent=10)

    assert [r[0] for r in results] == urls


@pytest.mark.asyncio
async def test_fetch_all_taskgroup_propagates_unhandled_failure():
    """If fetch_one raises something other than the timeout/HTTP errors
    it catches internally, the TaskGroup cancels the rest and the caller
    sees an ExceptionGroup containing the offender."""

    async def fake_fetch(session, semaphore, url, timeout_seconds=5.0):
        if "bad" in url:
            raise ValueError(f"unhandled error on {url}")
        await asyncio.sleep(0.01)
        return url, 200

    urls = [
        "https://example.com/1",
        "https://example.com/bad",
        "https://example.com/3",
    ]

    with patch.object(news, "fetch_one", fake_fetch):
        with pytest.raises(ExceptionGroup) as exc_info:
            await news.fetch_all(urls, max_concurrent=3)

    value_errors = [
        e for e in exc_info.value.exceptions if isinstance(e, ValueError)
    ]
    assert len(value_errors) == 1
    assert "bad" in str(value_errors[0])


@pytest.mark.asyncio
async def test_fetch_all_semaphore_caps_concurrency():
    """The Semaphore must never let more than max_concurrent fetches
    run at once. We patch fetch_one to track in-flight count and assert
    the peak."""

    in_flight = 0
    peak = 0

    async def tracking_fetch(session, semaphore, url, timeout_seconds=5.0):
        nonlocal in_flight, peak
        async with semaphore:
            in_flight += 1
            peak = max(peak, in_flight)
            await asyncio.sleep(0.005)
            in_flight -= 1
        return url, 200

    urls = [f"https://example.com/{i}" for i in range(20)]

    with patch.object(news, "fetch_one", tracking_fetch):
        await news.fetch_all(urls, max_concurrent=3)

    # The cap is "no more than 3"; we also confirm concurrency happened
    # at all (peak > 1) so the test fails if the semaphore was effectively
    # serializing every fetch.
    assert peak <= 3, f"peak was {peak}, expected at most 3"
    assert peak > 1, f"peak was {peak}; concurrency did not happen"


# ---------------------------------------------------------------------------
# Tests for cancellation behavior.
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_fetch_one_cancellation_releases_semaphore():
    """When fetch_one is cancelled mid-fetch, the `async with semaphore`
    block must still release the slot so the surrounding fetch_all can
    keep running. We start fetch_one as a task, cancel it, and confirm
    the semaphore is released."""

    class HangingCM:
        async def __aenter__(self):
            await asyncio.sleep(60)
            return MagicMock(status=200)

        async def __aexit__(self, *args):
            return None

    session = MagicMock()
    session.get = MagicMock(return_value=HangingCM())
    semaphore = asyncio.Semaphore(1)

    task = asyncio.create_task(
        news.fetch_one(
            session, semaphore, "https://example.com/hang"
        )
    )
    await asyncio.sleep(0)  # let the task start and acquire the semaphore
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task

    # If the semaphore was not released, this would hang.
    await asyncio.wait_for(semaphore.acquire(), timeout=0.5)


# ---------------------------------------------------------------------------
# The silent-test bug demonstration. Run this file with pytest in strict
# mode to see how the runner catches the case where the test body never
# actually awaits the coroutine. The block below is illustrative; in real
# code you would never write this, and pytest-asyncio strict mode flags
# the missing decorator.
# ---------------------------------------------------------------------------
#
# def test_silent_bug():
#     """This 'test' looks correct and is silently broken. The body of
#     fetch_one never runs because we forgot the @pytest.mark.asyncio
#     decorator and the `await`. Strict mode in pytest.ini catches it."""
#     session = fake_session(status=200)
#     semaphore = asyncio.Semaphore(1)
#     news.fetch_one(session, semaphore, "https://example.com/1")
#     # No await. fetch_one returned a coroutine object. Test passes.
