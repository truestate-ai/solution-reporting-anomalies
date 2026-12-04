"""Read-only local/container preview of calculated outputs. Apache-2.0."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from run import execute

ROOT = Path(__file__).resolve().parent
OUTPUT = Path(os.environ.get("SOLUTION_OUTPUT", "/tmp/truestate-solution-output"))
INPUT = Path(os.environ.get("SOLUTION_INPUT", str(ROOT / "sample.csv")))
ALLOWED = {"/": ("report.md", "text/plain; charset=utf-8"), "/report.md": ("report.md", "text/markdown; charset=utf-8"), "/analysis.json": ("analysis.json", "application/json"), "/provenance.json": ("provenance.json", "application/json")}
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/health":
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"status":"ready"}'); return
        if path not in ALLOWED:
            self.send_error(404); return
        filename, content_type = ALLOWED[path]
        body = (OUTPUT / filename).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *_args):
        pass
if __name__ == "__main__":
    execute(INPUT, OUTPUT)
    ThreadingHTTPServer((os.environ.get("SOLUTION_HOST", "127.0.0.1"), int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
