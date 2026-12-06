# Serves a site folder on a port, plus /__h.html: a harness that loads ?u=<page> in an iframe ?w=<width> wide
# and reports horizontal overflow (which elements stick out), so a headless browser can check narrow phones.
import functools, http.server, pathlib, sys

ROOT, PORT = sys.argv[1], int(sys.argv[2])
HARNESS = pathlib.Path(__file__).with_name("harness.html")

class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return str(HARNESS) if path.split("?")[0] == "/__h.html" else super().translate_path(path)
    def log_message(self, *a):
        pass

http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(H, directory=ROOT)).serve_forever()
