import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


class HolaHandler(BaseHTTPRequestHandler):
    def _respond(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/live":
            self._respond(200, b"ok")
            return

        if self.path != "/hola":
            self.send_error(404, "Not Found")
            return

        chao_url = os.environ.get("CHAO_URL", "").rstrip("/")
        if not chao_url:
            print("CHAO_URL is not configured", file=sys.stderr, flush=True)
            self._respond(500, b"CHAO_URL is not configured")
            return

        try:
            with urlopen(chao_url + "/chao", timeout=5) as response:
                chao_body = response.read()
        except HTTPError as error:
            print("ms-chao returned HTTP %d" % error.code, file=sys.stderr, flush=True)
            self._respond(502, b"ms-chao returned an error")
            return
        except (URLError, TimeoutError) as error:
            print("Could not reach ms-chao: %s" % error, file=sys.stderr, flush=True)
            self._respond(502, b"Could not reach ms-chao")
            return

        self._respond(200, b"hola > " + chao_body)

    def log_message(self, format, *args):
        print("%s - %s" % (self.address_string(), format % args), flush=True)


def main():
    port = int(os.environ.get("PORT", "8000"))
    if not 1024 < port < 65536:
        raise ValueError("PORT must be between 1025 and 65535")

    server = ThreadingHTTPServer(("0.0.0.0", port), HolaHandler)
    print("Serving on port %d" % port, flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()