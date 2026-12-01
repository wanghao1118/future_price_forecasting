"""Compatibility entry: the former frontend now redirects to Future Signal."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import newsdesk.server as base

CATEGORIES = base.CATEGORIES
DEFAULT_DATABASE = base.DEFAULT_DATABASE


class GoldHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/' or path == '/index.html' or path.startswith('/api/'):
            target = 'http://127.0.0.1:8765/'
            if path.startswith('/api/'):
                target = 'http://127.0.0.1:8765' + self.path
            self.send_response(307)
            self.send_header('Location', target)
            self.send_header('Content-Length', '0')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
        else:
            self.send_error(404, 'The legacy frontend has been retired')

    def do_HEAD(self):
        self.do_GET()


def create_server(host='127.0.0.1', port=8785, database=DEFAULT_DATABASE, seed_demo=False):
    if host not in {'127.0.0.1', 'localhost'}:
        raise ValueError('Compatibility entry must bind to localhost')
    return ThreadingHTTPServer((host, port), GoldHandler)


def main():
    parser = argparse.ArgumentParser(description='Future Signal legacy entry redirect')
    parser.add_argument('--port', type=int, default=8785)
    args = parser.parse_args()
    with create_server(port=args.port) as server:
        server.serve_forever()


if __name__ == '__main__':
    main()
