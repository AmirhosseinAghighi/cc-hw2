"""Plain-text HTTP API for the lab queue."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app.queue import join, take


def serve(host: str, port: int, data_dir: str) -> None:
    """Serve the queue until the process is stopped."""
    directory = Path(data_dir)
    directory.mkdir(parents=True, exist_ok=True)
    queue_path = directory / "queue.txt"

    class QueueHandler(BaseHTTPRequestHandler):
        def respond(self, status: int, body: str) -> None:
            payload = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self) -> None:
            if self.path == "/health":
                self.respond(200, "ok")
            else:
                self.respond(404, "not found")

        def do_POST(self) -> None:
            if self.path == "/join":
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if not 0 < length <= 65536:
                        raise ValueError("invalid request size")
                    request = json.loads(self.rfile.read(length).decode("utf-8"))
                    if not isinstance(request, dict):
                        raise ValueError("expected a JSON object")
                    ticket = join(queue_path, request.get("name"))
                except (ValueError, RecursionError):
                    self.respond(400, "invalid name")
                else:
                    self.respond(200, str(ticket))
            elif self.path == "/next":
                try:
                    name = take(queue_path)
                except LookupError:
                    self.respond(404, "empty")
                else:
                    self.respond(200, name)
            else:
                self.respond(404, "not found")

    class QueueServer(ThreadingHTTPServer):
        request_queue_size = 256

    with QueueServer((host, port), QueueHandler) as server:
        server.serve_forever()


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    data_dir = os.environ.get("DATA_DIR", "/data")
    serve("0.0.0.0", port, data_dir)


if __name__ == "__main__":
    main()
