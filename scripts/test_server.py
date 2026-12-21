#!/usr/bin/env python3
"""Static file server for the Playwright suite.

`python3 -m http.server` keeps a listen backlog of 5. Under Playwright's
parallel workers the kernel drops the overflow, so pages stall on
"Loading WASM…" or fail with ERR_SOCKET_NOT_CONNECTED. This is the same
server with a deep backlog and quiet logging.

Usage: python3 scripts/test_server.py [port] [directory]
"""

import functools
import http.server
import sys


class TestServer(http.server.ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True

    def handle_error(self, request, client_address):
        # A test that ends closes its page mid-response (often a 404 for a
        # voice clip). That is normal; do not print a traceback for it.
        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError)):
            return
        super().handle_error(request, client_address)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    directory = sys.argv[2] if len(sys.argv) > 2 else "www"
    handler = functools.partial(QuietHandler, directory=directory)
    with TestServer(("", port), handler) as httpd:
        httpd.serve_forever()
