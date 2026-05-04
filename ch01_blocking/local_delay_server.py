"""
A tiny local replacement for httpbin.org/delay/N.

Run this in a separate terminal if httpbin.org is unreachable or slow:

    python local_delay_server.py

Then change the URLs in news.py to:
    http://localhost:8000/delay/2
    http://localhost:8000/delay/1
    ...

The server listens on port 8000 and returns 200 OK after the requested
delay in seconds. Only standard library; no extra dependencies.
"""

import time
from http.server import BaseHTTPRequestHandler, HTTPServer


class DelayHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        # URL shape: /delay/N where N is an integer number of seconds
        try:
            seconds = int(self.path.rsplit("/", 1)[-1])
        except ValueError:
            seconds = 0
        time.sleep(seconds)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(f"slept {seconds}s\n".encode())

    def log_message(self, format: str, *args: object) -> None:
        # Silence the default per-request logging; the chapter's lesson
        # is in the timing of news.py, not in this server's chatter.
        return


if __name__ == "__main__":
    server = HTTPServer(("localhost", 8000), DelayHandler)
    print("Local delay server listening on http://localhost:8000")
    print("Use URLs like http://localhost:8000/delay/2")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping.")
        server.server_close()
