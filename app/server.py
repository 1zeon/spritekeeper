"""Zero-dependency web server. On a Sprite this is reachable at the
Sprite's HTTPS URL; locally it runs on http://127.0.0.1:8080."""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .agent import Memory, triage, morning_brief
from .connector import load_items, discover_gateway

ROOT = Path(__file__).resolve().parent.parent
MEMORY_PATH = Path(os.environ.get("SPRITEKEEPER_MEMORY",
                                  ROOT / "data" / "memory.json"))
REPOS = [r.strip() for r in os.environ.get("SPRITEKEEPER_REPOS", "").split(",")
         if r.strip()]
OWNER = os.environ.get("SPRITEKEEPER_OWNER", "friend")


def state() -> dict:
    memory = Memory(MEMORY_PATH)
    items, source = load_items(REPOS)
    scored = triage(items, memory)
    gateway, how = discover_gateway()
    return {
        "source": source,
        "connector": {"provider": "github", "connected": bool(gateway),
                      "discovery": how},
        "memory": memory.data,
        "items": [s.to_dict() for s in scored],
        "brief": morning_brief(scored, OWNER),
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            html = (ROOT / "static" / "index.html").read_bytes()
            self._send(200, html, "text/html; charset=utf-8")
        elif path == "/api/state":
            self._send(200, json.dumps(state(), ensure_ascii=False))
        elif path == "/api/brief":
            self._send(200, state()["brief"], "text/markdown; charset=utf-8")
        elif path == "/healthz":
            self._send(200, json.dumps({"ok": True, "agent": "SpriteKeeper"}))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except ValueError:
            payload = {}
        memory = Memory(MEMORY_PATH)
        actions = {
            "/api/dismiss": lambda: memory.dismiss(payload["id"]),
            "/api/approve": lambda: memory.approve(payload["id"]),
            "/api/mute-label": lambda: memory.mute_label(payload["label"]),
            "/api/pin-repo": lambda: memory.pin_repo(payload["repo"]),
        }
        if path in actions and payload:
            try:
                actions[path]()
            except KeyError:
                self._send(400, json.dumps({"error": "missing field"}))
                return
            self._send(200, json.dumps(state(), ensure_ascii=False))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def log_message(self, fmt, *args):  # keep Sprite logs readable
        print(f"[spritekeeper] {fmt % args}")


def main():
    port = int(os.environ.get("PORT", "8080"))
    print(f"SpriteKeeper listening on 0.0.0.0:{port} "
          f"(memory: {MEMORY_PATH}, repos: {REPOS or 'demo data'})")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
