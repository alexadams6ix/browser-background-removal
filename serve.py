"""Serves this folder on http://127.0.0.1:8791 and keeps what bench.html sends: masks and times go to out/."""
import http.server, os, re, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kw):
        super().__init__(*args, directory=HERE, **kw)

    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")  # changed pictures and lists are read again
        super().end_headers()

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        ask = dict(urllib.parse.parse_qsl(url.query))
        body = self.rfile.read(int(self.headers["content-length"]))
        key = re.sub(r"[^\w.-]", "", ask["k"]).lstrip(".")
        if url.path == "/log":
            with open(f"{HERE}/out/{key}.jsonl", "wb" if b'"at":"start"' in body else "ab") as f:
                f.write(body + b"\n")
        else:
            os.makedirs(f"{HERE}/out/{key}", exist_ok=True)
            with open(f"{HERE}/out/{key}/{int(ask['n']):03d}.bin", "wb") as f:
                f.write(body)
        self.send_response(200)
        self.end_headers()


os.makedirs(f"{HERE}/out", exist_ok=True)
print("http://127.0.0.1:8791/bench.html?m=u2netp&d=wasm")
http.server.ThreadingHTTPServer(("127.0.0.1", 8791), Handler).serve_forever()
