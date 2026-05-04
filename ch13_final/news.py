"""
Chapter 13 version of news.py: the book's final artifact.

Combines everything the book has taught into one runnable script:

- aiohttp for the network calls (Chapter 5)
- asyncio.to_thread for the BeautifulSoup parsing (Chapter 11's bug, Chapter 13's fix)
- asyncio.TaskGroup + asyncio.Semaphore for structured concurrency (Chapter 10)
- contextvars for per-fetch trace IDs in log output (Chapter 10)
- Signal handlers for SIGINT and SIGTERM
- Graceful shutdown that cancels in-flight Tasks, lets them clean up,
  and exits with a tally of successes and failures
- A small CLI shim so the script is runnable from a sync shell

Hit Ctrl+C while it is running and watch the shutdown messages print.

Install: pip install aiohttp beautifulsoup4
Requires Python 3.11+ for asyncio.TaskGroup, asyncio.timeout, and except*.
"""

from __future__ import annotations

import asyncio
import contextvars
import logging
import signal
import time
import uuid

import aiohttp
from bs4 import BeautifulSoup

NUM_SITES = 20
MAX_CONCURRENT = 5
PER_FETCH_TIMEOUT = 5.0

SITES = ["https://httpbin.org/html"] * NUM_SITES

# A trace ID per coroutine, visible in every log line that coroutine produces.
trace_id: contextvars.ContextVar[str] = contextvars.ContextVar("trace_id", default="-")


class TraceFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.trace_id = trace_id.get()
        return True


def setup_logging() -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s [%(trace_id)s] %(message)s"))
    handler.addFilter(TraceFilter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])


def parse_title(body: str) -> str:
    """Synchronous BeautifulSoup parse. Runs on a worker thread (via
    asyncio.to_thread), off the event loop's thread, so the loop stays
    responsive while the parser walks the document."""
    soup = BeautifulSoup(body, "html.parser")
    h1 = soup.find("h1")
    return h1.text if h1 else "(no title)"


async def fetch_one(
    session: aiohttp.ClientSession,
    semaphore: asyncio.Semaphore,
    url: str,
) -> tuple[str, str]:
    trace_id.set(uuid.uuid4().hex[:8])
    async with semaphore:
        try:
            async with asyncio.timeout(PER_FETCH_TIMEOUT):
                async with session.get(url) as response:
                    body = await response.text()
                    title = await asyncio.to_thread(parse_title, body)
                    logging.info("ok    %s -> %s", url, title)
                    return url, title
        except (TimeoutError, aiohttp.ClientError) as exc:
            logging.info("fail  %s -> %s", url, exc.__class__.__name__)
            return url, f"FAILED: {exc.__class__.__name__}"


async def main() -> None:
    """The async entry point. Builds the session, the semaphore, and the
    TaskGroup; gathers per-fetch results; reports a tally."""
    setup_logging()
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    successes = 0
    failures = 0
    cancelled = 0
    tasks: list[asyncio.Task[tuple[str, str]]] = []
    start = time.perf_counter()

    try:
        async with aiohttp.ClientSession() as session:
            async with asyncio.TaskGroup() as tg:
                tasks = [
                    tg.create_task(fetch_one(session, semaphore, url))
                    for url in SITES
                ]
    except* asyncio.CancelledError:
        logging.info("shutdown signal received; tallying partial results")

    for task in tasks:
        if task.cancelled():
            cancelled += 1
        elif task.done() and task.exception() is None:
            _, result = task.result()
            if result.startswith("FAILED"):
                failures += 1
            else:
                successes += 1

    elapsed = time.perf_counter() - start
    logging.info(
        "done in %.1fs: %d ok, %d failed, %d cancelled",
        elapsed,
        successes,
        failures,
        cancelled,
    )


def install_shutdown_handlers(main_task: asyncio.Task) -> None:
    """Cancel the main task on SIGINT/SIGTERM. Cancelling the TaskGroup's
    enclosing task propagates cancellation to every child."""
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, _request_shutdown, sig, main_task)


def _request_shutdown(sig: signal.Signals, main_task: asyncio.Task) -> None:
    logging.info("received %s; cancelling in-flight work", sig.name)
    main_task.cancel()


async def _run() -> None:
    main_task = asyncio.create_task(main())
    install_shutdown_handlers(main_task)
    try:
        await main_task
    except asyncio.CancelledError:
        pass


def cli() -> None:
    """Sync CLI shim. The single asyncio.run boundary between the OS and
    the asyncio loop. Everything async lives below this line."""
    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        # Belt-and-suspenders: if the signal arrives before the handler is
        # installed, this swallows the traceback and exits cleanly.
        pass


if __name__ == "__main__":
    cli()
