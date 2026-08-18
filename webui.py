#!/usr/bin/env python3
"""recipe-genie web UI — zero-dependency stdlib HTTP server.

Run:  python webui.py [--port 8000]
Then open http://localhost:8000/ and type the ingredients you have.
"""
from __future__ import annotations

import argparse
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from recipe_genie import suggest

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<title>recipe-genie</title><style>body{font-family:system-ui,Segoe UI,Arial;max-width:720px;margin:2rem auto;padding:0 1rem}
input,button{padding:.5rem;font-size:1rem}pre{background:#f4f4f4;padding:1rem;border-radius:8px;white-space:pre-wrap}</style>
</head><body><h1>recipe-genie</h1>
<p>Type the ingredients you have (comma-separated). Free-stack, no API keys.</p>
<form method="post"><input name="have" size="60" placeholder="eggs, milk, flour">
<input type="submit" value="Suggest"></form>{result}</body></html>"""


def _render_result(have: str) -> str:
    results = suggest([h for h in have.split(",") if h.strip()], top=8)
    if not results:
        return "<pre>No recipes matched. Try more ingredients.</pre>"
    lines = []
    for res in results:
        r = res["recipe"]
        lines.append(f"=== {r['name']} (coverage {res['coverage']*100:.0f}%) ===")
        lines.append("Ingredients: " + ", ".join(r.get("ingredients", [])))
        if res["missing"]:
            lines.append("Missing: " + ", ".join(res["missing"]))
        for i, step in enumerate(r.get("steps", []), 1):
            lines.append(f"  {i}. {step}")
        lines.append("")
    return "<pre>" + html.escape("\n".join(lines)) + "</pre>"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._send(PAGE.format(result=""))

    def do_POST(self):
        length = int(self.headers.get("content-length", 0))
        body = self.rfile.read(length).decode("utf-8", "replace")
        have = parse_qs(body).get("have", [""])[0]
        self._send(PAGE.format(result=_render_result(have)))

    def _send(self, content: str):
        payload = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


def main() -> int:
    ap = argparse.ArgumentParser(description="recipe-genie web UI")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1")
    args = ap.parse_args()
    srv = HTTPServer((args.host, args.port), Handler)
    print(f"recipe-genie web UI on http://{args.host}:{args.port}/")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
