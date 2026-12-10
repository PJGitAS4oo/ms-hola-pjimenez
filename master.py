import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from urllib.request import urlopen


class HolaHandler(BaseHTTPRequestHandler):
    def respond(self, status, body):
        encoded_body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded_body)))
        self.end_headers()
        self.wfile.write(encoded_body)

    def do_GET(self):
        if self.path == "/live":
            self.respond(200, "ok")
            return

        if self.path != "/hola":
            self.send_error(404, "Not Found")
            return

        chao_url = os.environ.get("CHAO_URL", "").rstrip("/")
        if not chao_url:
            self.respond(500, "CHAO_URL is not configured")
            return

        try:
            with urlopen(chao_url + "/chao", timeout=5) as response:
                chao_response = response.read().decode("utf-8")
        except URLError:
            self.respond(502, "Unable to reach ms-chao")
            return

        self.respond(200, "hola > " + chao_response)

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
