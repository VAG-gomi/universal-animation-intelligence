"""Stdlib HTTP API/UI for UAI full stack. No external service."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from .core import executive_plan, ROOT

OUT = ROOT / "examples/fullstack"

class H(BaseHTTPRequestHandler):
    def _send(self, body, ctype="application/json", code=200):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b))); self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            p = OUT / "index.html"
            self._send(p.read_bytes() if p.exists() else b"run pipeline first",
                       "text/html")
        elif self.path == "/api/health":
            self._send(json.dumps({"ok": True, "app": "UAI full stack v1",
                                   "unseen": "FAIL kept", "likeness": "UNKNOWN"}))
        elif self.path == "/api/results":
            p = OUT / "results.json"
            self._send(p.read_bytes() if p.exists() else b"{}", code=200 if p.exists() else 404)
        elif self.path.endswith(".mp4"):
            p = OUT / Path(self.path).name
            self._send(p.read_bytes(), "video/mp4") if p.exists() else self._send(b"{}", code=404)
        else:
            self._send(b"{}", code=404)
    def do_POST(self):
        if self.path != "/api/plan":
            return self._send(b"{}", code=404)
        n = int(self.headers.get("Content-Length", 0))
        try:
            req = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            req = {}
        self._send(json.dumps(executive_plan(str(req.get("instruction", "")))))
    def log_message(self, *a):
        pass

def serve(port=8765):
    print(f"UAI full stack UI http://127.0.0.1:{port}/")
    HTTPServer(("127.0.0.1", port), H).serve_forever()
