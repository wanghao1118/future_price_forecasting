"""Live workbench gateway: add indicator MCP without restarting active workers.

All existing application state and jobs remain owned by the original server.
Indicator tests and read-only macro archive views are handled here. The
original frontend can read those views without restarting its experiment owner.
"""

from front_end.paths import OPS_RUNTIME_ROOT

from front_end.paths import APP_ROOT, PROJECT_ROOT
import argparse
import fcntl
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from .service import MacroFactorsSearch, service_row, TOOL
from mcp.indicator_search.service import IndicatorSearch, service_row as indicator_service_row
from front_end.macro_data_api import PATHS as ARCHIVE_PATHS, read as read_archive

DEFAULT_PORT = 18768
STATE = OPS_RUNTIME_ROOT / 'service'
HOP_HEADERS = {'connection', 'keep-alive', 'proxy-authenticate', 'proxy-authorization',
               'te', 'trailer', 'transfer-encoding', 'upgrade', 'host', 'content-length'}


class Gateway(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port=DEFAULT_PORT, backend_port=8765, indicators=None, contract_indicators=None):
        self.backend_port = backend_port
        self.indicators = indicators or MacroFactorsSearch()
        self.contract_indicators = contract_indicators if contract_indicators is not None else IndicatorSearch()
        super().__init__(('127.0.0.1', port), Handler)


class Handler(BaseHTTPRequestHandler):
    def response(self, value, status=200):
        body = json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def valid_request(self):
        try:
            host = urlsplit('http://' + self.headers.get('Host', ''))
            if host.hostname not in {'localhost', '127.0.0.1'} or host.port != self.server.server_port:
                raise ValueError()
            origin = self.headers.get('Origin')
            if origin:
                parsed = urlsplit(origin)
                if (parsed.scheme != 'http' or parsed.hostname not in {'localhost', '127.0.0.1'}
                        or parsed.port != self.server.server_port):
                    raise ValueError()
        except ValueError:
            self.response(dict(error='只接受本机工作台请求'), 403)
            return False
        return True

    def dispatch(self):
        if not self.valid_request():
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 <= size <= 8 * 1024 * 1024 or self.headers.get('Transfer-Encoding'):
                raise ValueError()
            body = self.rfile.read(size) if size else None
        except ValueError:
            self.response(dict(error='请求大小或格式无效'), 400)
            return
        path = urlsplit(self.path).path.rstrip('/')
        if self.command in {'GET', 'HEAD'} and path in ARCHIVE_PATHS:
            try:
                value, status = read_archive(path, urlsplit(self.path).query)
            except Exception:
                value, status = dict(error='本地宏观数据档案暂不可用'), 503
            self.response(value, status)
            return
        if self.command == 'GET' and path == '/api/macro-factors-search/health':
            self.response(dict(status='ok', service='Macro Factors Search', backend_port=self.server.backend_port))
            return
        if self.command == 'POST' and path == '/api/trading-return/mcp-test':
            try:
                data = json.loads(body or b'{}')
            except (ValueError, UnicodeError):
                self.response(dict(error='请求不是有效 JSON'), 400)
                return
            if isinstance(data, dict) and data.get('server') == 'indicator-search':
                if self.headers.get('Content-Type', '').split(';')[0].strip() != 'application/json':
                    self.response(dict(error='需要 application/json'), 415)
                    return
                try:
                    self.response(self.server.contract_indicators.call({k:v for k,v in data.items() if k != 'server'}))
                except Exception:
                    self.response(dict(status='unavailable', rows=[], returned_count=0, reason='service_failed_closed'), 503)
                return
            if isinstance(data, dict) and data.get('server') == 'macro-factors-search':
                if self.headers.get('Content-Type', '').split(';')[0].strip() != 'application/json':
                    self.response(dict(error='需要 application/json'), 415)
                    return
                allowed = {'server', *TOOL['inputSchema']['properties']}
                if set(data) - allowed:
                    self.response(dict(error='指标查询字段无效'), 400)
                    return
                try:
                    self.response(self.server.indicators.call({k:v for k,v in data.items() if k != 'server'}))
                except Exception:
                    self.response(dict(status='unavailable', rows=[], returned_count=0, reason='service_failed_closed'), 503)
                return
        connection = HTTPConnection('127.0.0.1', self.server.backend_port, timeout=180)
        try:
            headers = {k:v for k,v in self.headers.items() if k.lower() not in HOP_HEADERS}
            headers['Host'] = 'localhost:%d' % self.server.backend_port
            if 'Origin' in headers:
                headers['Origin'] = 'http://localhost:%d' % self.server.backend_port
            connection.request(self.command, self.path, body=body, headers=headers)
            response = connection.getresponse()
            payload = response.read()
            changed = False
            if self.command == 'GET' and path == '/api/trading-return' and response.status == 200:
                value = json.loads(payload)
                for row in (service_row(), indicator_service_row()):
                    if not any(existing.get('id') == row['id'] for existing in value.get('mcp', [])):
                        value['mcp'] = [*value.get('mcp', []), row]
                        changed = True
                if changed:
                    payload = json.dumps(value, ensure_ascii=False).encode('utf-8')
            self.send_response(response.status)
            for name, value in response.getheaders():
                if name.lower() not in HOP_HEADERS | {'server', 'date', 'content-encoding' if changed else ''}:
                    self.send_header(name, value)
            self.send_header('Content-Length', response.getheader('Content-Length', '0') if self.command == 'HEAD' else str(len(payload)))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(payload)
        except (OSError, ValueError):
            self.response(dict(error='工作台后端暂不可用'), 502)
        finally:
            connection.close()

    do_GET = do_HEAD = do_POST = do_PUT = do_DELETE = dispatch


def main(argv=None):
    parser = argparse.ArgumentParser(description='Live indicator MCP workbench gateway')
    parser.add_argument('--port', type=int, default=DEFAULT_PORT)
    parser.add_argument('--backend-port', type=int, default=8765)
    args = parser.parse_args(argv)
    if args.port == args.backend_port:
        parser.error('Gateway and backend ports must differ')
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / 'macro-factors-gateway.lock').open('a+') as lock:
        # A future supervisor can wait for an already running gateway rather
        # than starting a duplicate listener or stopping existing worker tasks.
        fcntl.flock(lock, fcntl.LOCK_EX)
        pid_path = STATE / 'macro-factors-gateway.pid'
        pid_path.write_text(str(os.getpid()))
        server = Gateway(args.port, args.backend_port)
        try:
            print('Macro Factors Search gateway listening on localhost:%d' % args.port, flush=True)
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
            pid_path.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
