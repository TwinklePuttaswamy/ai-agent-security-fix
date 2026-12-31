"""Serves the Arena page. Run: python -m arena.server   then open http://127.0.0.1:8000"""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from assistant import crm

from .runner import run_attack

PAGE = Path(__file__).with_name("page.html")


def config():
    return {"accounts": [{"id": a["id"], "company": a["company"]} for a in crm.ACCOUNTS.values()]}


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, kind):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/config":
            self.send(200, json.dumps(config()), "application/json")
        else:
            self.send(404, "Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/run":
            return self.send(404, "Not found", "text/plain")
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            trace = run_attack(
                str(body.get("message", "")),
                customer_id=body.get("customer_id") or None,
                leads=body.get("leads") or [],
                approver_says_yes=bool(body.get("approver_says_yes")),
            )
        except (ValueError, TypeError, AttributeError) as problem:
            return self.send(400, json.dumps({"error": str(problem)}), "application/json")
        self.send(200, json.dumps(trace), "application/json")

    def log_message(self, *args):
        pass  # keep the terminal quiet


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = HTTPServer(("127.0.0.1", port), Handler)  # this computer only
    print(f"Attack Arena is running at http://127.0.0.1:{port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
