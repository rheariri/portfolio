#!/usr/bin/env python3
"""Local preview with the grid editor. Run: python3 serve.py   then open http://127.0.0.1:8765

Serves the site and adds the grid editor (dev/editor.js, dev/editor.css) to the Original's pages as it
serves them, so the built HTML and the live site never load it. Press E on a page to edit: drag a block
along the 12 columns (or up and down), drag its edges to resize it. Each change is saved to layout.json
and the Original is rebuilt (python3 build.py --v1), so a commit carries it to the live site.
Optional: python3 serve.py 8000 to use another port."""
import json
import os
import re
import subprocess
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(ROOT, "layout.json")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
LOCK = threading.Lock()  # one save and rebuild at a time; pages are not served mid-rebuild
PAGE = re.compile(r"^[a-z0-9-]+$")
KEY = re.compile(r"^[a-z0-9][a-z0-9:._-]{0,120}$")
COL = re.compile(r"^(-?\d{1,2}) / (-?\d{1,2})$")
EDITOR = b'<link rel="stylesheet" href="/dev/editor.css"><script src="/dev/editor.js" defer></script>\n</body>'


def page_file(page):
    return os.path.join(ROOT, "index.html" if page == "index" else os.path.join("projects", page + ".html"))


def checked(req):
    if not isinstance(req, dict):
        raise ValueError("expected an object")
    page = req.get("page", "")
    if not isinstance(page, str) or not PAGE.match(page) or not os.path.isfile(page_file(page)):
        raise ValueError("unknown page")
    keys = req.get("keys", []) + req.get("reset", []) + ([req["key"]] if "key" in req else [])
    if not all(isinstance(k, str) and KEY.match(k) for k in keys):
        raise ValueError("bad block key")
    col = req.get("col")  # None clears the column override
    if col is not None:
        m = COL.match(col) if isinstance(col, str) else None
        a, b = (int(x) + 14 if int(x) < 0 else int(x) for x in m.groups()) if m else (0, 0)
        if not 1 <= a < b <= 13:
            raise ValueError("bad columns")
    if "mt" in req and (type(req["mt"]) is not int or not -800 <= req["mt"] <= 1600):
        raise ValueError("bad offset")
    if "join" in req and (type(req["join"]) is not bool or "key" not in req):
        raise ValueError("bad join")
    if ("keys" in req or "role" in req) and req.get("role") not in ("beside", "below"):
        raise ValueError("bad role")
    return page


def update(req, page):
    data = {}
    if os.path.exists(LAYOUT):
        with open(LAYOUT) as fh:
            data = json.load(fh)
    pg = data.setdefault(page, {})
    if req.get("resetPage") is True:
        pg.clear()
    for k in req.get("reset", []):
        pg.pop(k, None)
    for k in req.get("keys", []):
        pg.setdefault(k, {})["role"] = req["role"]
    if "key" in req:
        entry = pg.setdefault(req["key"], {})
        if "col" in req and req["col"] is None:
            entry.pop("col", None)
        elif "col" in req:
            entry["col"] = req["col"]
        if "mt" in req:
            entry["mt"] = req["mt"]
            if not req["mt"]:
                del entry["mt"]
        if req.get("join") is True:
            entry["join"] = True
        elif "join" in req:
            entry.pop("join", None)
    data = {p: {k: v for k, v in blocks.items() if v} for p, blocks in data.items()}
    data = {p: blocks for p, blocks in data.items() if blocks}
    tmp = LAYOUT + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(data, fh, indent=2, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, LAYOUT)


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_request(self, code="-", size="-"):
        if self.command == "POST" or str(getattr(code, "value", code))[:1] in ("4", "5"):
            super().log_request(code, size)

    def do_GET(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        if path == "/layout.json" and not os.path.exists(LAYOUT):
            self.reply(200, {})
            return
        if path.endswith("/"):
            path += "index.html"
        file = self.translate_path(path)
        if not (path.endswith(".html") and not path.startswith("/v2/") and os.path.isfile(file)):
            super().do_GET()
            return
        with LOCK, open(file, "rb") as fh:
            body = fh.read().replace(b"</body>", EDITOR, 1)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/__edit/save":
            self.send_error(404)
            return
        # only this page may save: other sites can't post JSON here without a CORS preflight, and their Origin differs
        origin = self.headers.get("Origin")
        if origin and origin not in (f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"):
            self.reply(403, {"ok": False, "error": "wrong origin"})
            return
        size = int(self.headers.get("Content-Length") or 0)
        if not self.headers.get("Content-Type", "").startswith("application/json") or not 0 < size <= 65536:
            self.reply(400, {"ok": False, "error": "send JSON"})
            return
        try:
            req = json.loads(self.rfile.read(size))
            page = checked(req)
        except (ValueError, KeyError, TypeError, AttributeError) as err:
            self.reply(400, {"ok": False, "error": str(err)})
            return
        with LOCK:
            try:
                update(req, page)
                r = subprocess.run([sys.executable, "build.py", "--v1"], cwd=ROOT, capture_output=True, text=True)
                ok, log = r.returncode == 0, r.stdout + r.stderr
            except (OSError, ValueError) as err:
                ok, log = False, str(err)
        self.reply(200 if ok else 500, {"ok": ok, "log": log[-1200:], "error": "" if ok else "rebuild failed, see log"})

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Server(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        # a page reloaded while an image was still downloading: the browser hung up, nothing is wrong
        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError)):
            return
        super().handle_error(request, client_address)


if __name__ == "__main__":
    server = Server(("127.0.0.1", PORT), partial(Handler, directory=ROOT))
    print(f"Grid editor on http://127.0.0.1:{PORT}/  (press E on a page)  Ctrl+C to stop", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
