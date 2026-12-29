"""A small dependency-free HTTP health API used in the DevOps lab."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


SERVICE_NAME = "container-health-api"
VERSION = "1.0.0"
ROUTES = {
    "/": {"service": SERVICE_NAME, "endpoints": ["/health", "/ready", "/status"]},
    "/health": {"status": "healthy"},
    "/ready": {"status": "ready"},
    "/status": {"service": SERVICE_NAME, "version": VERSION, "status": "running"},
}


class Handler(BaseHTTPRequestHandler):
    """Return JSON responses without exposing host or environment details."""

    server_version = SERVICE_NAME
    sys_version = ""

    def _send_json(self, code, payload, include_body=True):
        content = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if include_body:
            self.wfile.write(content)

    def _get(self, include_body=True):
        path = urlsplit(self.path).path
        payload = ROUTES.get(path)
        if payload is None:
            self._send_json(404, {"error": "not found"}, include_body)
        else:
            self._send_json(200, payload, include_body)

    def do_GET(self):
        self._get()

    def do_HEAD(self):
        self._get(include_body=False)

    def do_POST(self):
        self._send_json(405, {"error": "method not allowed"})

    do_PUT = do_POST
    do_DELETE = do_POST
    do_PATCH = do_POST


def main():
    host = os.getenv("HOST", "127.0.0.1")
    try:
        port = int(os.getenv("PORT", "8080"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        raise SystemExit("PORT must be an integer between 1 and 65535.") from None

    with ThreadingHTTPServer((host, port), Handler) as server:
        print(f"{SERVICE_NAME} listening on {host}:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
