"""Local helper for rendering the 360° turntable.

Serves capture.html and accepts POST /frame/<n> (a WebP still) into OUT_DIR.
    python3 scripts/turntable/server.py <out_dir> [port]
"""
import http.server, os, re, sys
from functools import partial

OUT = os.path.abspath(sys.argv[1])
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8766
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        m = re.fullmatch(r"/frame/(\d{1,4})", self.path)
        if not m:
            self.send_error(404)
            return
        n = int(self.headers.get("Content-Length", 0))
        if n <= 0 or n > 8_000_000:
            self.send_error(413)
            return
        with open(os.path.join(OUT, f"frame_{int(m.group(1)):03d}.webp"), "wb") as f:
            f.write(self.rfile.read(n))
        self.send_response(204)
        self.end_headers()

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, directory=HERE)).serve_forever()
