"""Try the assistant with your own tickets: run python3 app.py, then open http://localhost:8020

Only this computer can reach the page, and nothing you type is saved.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from build_demo import build
from helpdesk.assistant import handle

HOSTS = ("localhost:8020", "127.0.0.1:8020")


def make_handler(ai):
    class Page(BaseHTTPRequestHandler):
        def reply(self, code, kind, body):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.reply(200, "text/html; charset=utf-8", build(live=True).encode())
            else:
                self.reply(404, "text/plain", b"Not found")

        def do_POST(self):
            # Other websites open in the browser shouldn't be able to use this page.
            if self.path != "/sort" or self.headers.get("Host") not in HOSTS or self.headers.get("Content-Type") != "application/json":
                return self.reply(403, "text/plain", b"Not allowed")
            try:
                size = min(int(self.headers.get("Content-Length", 0)), 10_000)
                text = str(json.loads(self.rfile.read(size))["text"])[:600]
            except (ValueError, KeyError, TypeError):
                return self.reply(400, "text/plain", b"Send a ticket as text")
            self.reply(200, "application/json", json.dumps(handle(text, *ai.ask(text))).encode())

        def log_message(self, *args):
            pass  # tickets and requests are never logged

    return Page


if __name__ == "__main__":
    from helpdesk.apple_ai import AppleAI

    print("Open http://localhost:8020 (press Control-C to stop)")
    HTTPServer(("127.0.0.1", 8020), make_handler(AppleAI())).serve_forever()
