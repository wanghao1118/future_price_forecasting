"""Verify the live adapter without touching real workers or model providers."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import Mock, patch

from mcp.macro_factors_search.gateway import Gateway
from mcp.macro_factors_search.service import service_row


class IndicatorGatewayTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.rows = [dict(id='local-search', name='Local Search')]
        outer = self
        class Backend(BaseHTTPRequestHandler):
            def do_GET(self):
                outer.calls.append(dict(method='GET', path=self.path, headers=dict(self.headers)))
                body = json.dumps(dict(mcp=outer.rows)).encode()
                self.send_response(200);self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            def do_HEAD(self):
                self.send_response(200);self.send_header('Content-Length','123');self.end_headers()
            def do_POST(self):
                body = self.rfile.read(int(self.headers.get('Content-Length',0)))
                outer.calls.append(dict(method='POST',path=self.path,headers=dict(self.headers),body=json.loads(body)))
                self.send_response(200);self.send_header('Content-Length','2');self.end_headers();self.wfile.write(b'{}')
            def log_message(self,*args): pass
        self.backend = ThreadingHTTPServer(('127.0.0.1',0),Backend)
        self.indicators = Mock()
        self.indicators.call.return_value = dict(status='ok', rows=[dict(value=1)], returned_count=1)
        self.contract_indicators = Mock()
        self.contract_indicators.call.return_value = dict(status='ok', rows=[dict(close=105)], returned_count=1)
        self.gateway = Gateway(port=0,backend_port=self.backend.server_port,indicators=self.indicators,
                               contract_indicators=self.contract_indicators)
        self.gateway.RequestHandlerClass.log_message = lambda *args: None
        self.threads=[]
        for server in [self.backend,self.gateway]:
            t=threading.Thread(target=server.serve_forever,daemon=True);t.start();self.threads.append(t)
        self.base='http://localhost:%d' % self.gateway.server_port

    def tearDown(self):
        self.gateway.shutdown();self.backend.shutdown()
        self.gateway.server_close();self.backend.server_close()
        for t in self.threads:t.join(3)

    def request(self,path,body=None,headers=None,method=None):
        data=json.dumps(body).encode() if body is not None else None
        request=Request(self.base+path,data=data,headers={'Content-Type':'application/json',**(headers or {})},method=method)
        try:r=urlopen(request,timeout=5)
        except HTTPError as error:r=error
        with r:
            content=r.read()
            return r.status,json.loads(content) if content else None,dict(r.headers)

    def test_catalog_extension_is_unique_and_other_gets_reach_existing_server(self):
        _,data,_=self.request('/api/trading-return')
        self.assertEqual([r['id'] for r in data['mcp']],['local-search','macro-factors-search','indicator-search'])
        self.rows.append(service_row())
        _,data,_=self.request('/api/trading-return')
        self.assertEqual(len(data['mcp']),3)
        self.request('/api/evaluations')
        self.assertEqual(self.calls[-1]['path'],'/api/evaluations')
        self.assertEqual(self.calls[-1]['headers']['Host'],'localhost:%d' % self.backend.server_port)

    def test_cl_month_reaches_macro_service(self):
        args = dict(factor_name='wti_settlement', contract='CLZ26',
                    start_date='2026-10-01', end_date='2026-10-20')
        status, _, _ = self.request('/api/trading-return/mcp-test', dict(args, server='macro-factors-search'))
        self.assertEqual(status, 200)
        self.indicators.call.assert_called_once_with(args)
        self.assertEqual(self.calls, [])

    def test_indicator_search_dispatches_to_independent_service(self):
        request=dict(server='macro-factors-search',factor_name='dxy',start_date='2026-11-16',end_date='2026-11-20',data_cutoff='2026-11-26T08:00:00Z')
        status,result,_=self.request('/api/trading-return/mcp-test',request)
        self.assertEqual((status,result['status']),(200,'ok'))
        self.assertEqual(self.calls,[])
        self.indicators.call.assert_called_once_with({k:v for k,v in request.items() if k!='server'})
        self.assertEqual(self.request('/api/trading-return/mcp-test',dict(request,question='extra'))[0],400)

    def test_contract_indicator_search_uses_its_own_service_and_same_origin_policy(self):
        request = dict(server='indicator-search', contract_name='SC2701', start_date='2026-11-16',
                       end_date='2026-11-20', data_cutoff='2026-11-21T12:00:00+08:00')
        status, result, _ = self.request('/api/trading-return/mcp-test', request, headers={'Origin':self.base})
        self.assertEqual((status, result['rows']), (200, [dict(close=105)]))
        self.contract_indicators.call.assert_called_once_with({k:v for k,v in request.items() if k!='server'})
        self.indicators.call.assert_not_called()
        self.assertEqual(self.calls, [])
        self.assertEqual(self.request('/api/trading-return/mcp-test', request, headers={'Origin':'http://localhost:1'})[0], 403)
        self.assertEqual(self.request('/api/trading-return/mcp-test', request, headers={'Content-Type':'text/plain'})[0], 415)

    def test_existing_post_forwards_validated_origin_without_changing_payload(self):
        body=dict(server='local-search',question='test',cutoff='test',keywords='gold')
        self.assertEqual(self.request('/api/trading-return/mcp-test',body,headers={'Origin':self.base})[0],200)
        self.assertEqual(self.calls[0]['body'],body)
        self.assertEqual(self.calls[0]['headers']['Origin'],'http://localhost:%d' % self.backend.server_port)

    def test_foreign_origin_and_host_are_rejected_before_backend_or_agent(self):
        for headers in [dict(Origin='https://example.invalid'),dict(Host='example.invalid'),dict(Origin='http://localhost:1')]:
            self.assertEqual(self.request('/api/trading-return/mcp-test',{},headers=headers)[0],403)
        self.assertEqual(self.calls,[])
        self.indicators.call.assert_not_called()

    def test_archive_reads_are_live_without_relaxing_same_origin_policy(self):
        origin='http://127.0.0.1:%d' % self.backend.server_port
        with patch('mcp.macro_factors_search.gateway.read_archive',return_value=({'total':4480},200)) as read:
            status,data,headers=self.request('/api/macro-news/series?indicator=oil_sc_monthly_market',headers={'Origin':self.base})
            self.assertEqual((status,data['total']),(200,4480))
            self.assertNotIn('Access-Control-Allow-Origin',headers)
            read.assert_called_once_with('/api/macro-news/series','indicator=oil_sc_monthly_market')
            self.assertEqual(self.calls,[])
            self.assertEqual(self.request('/api/macro-news/series',headers={'Origin':'http://localhost:1'})[0],403)
            self.assertEqual(self.request('/api/macro-news/series',headers={'Origin':origin})[0],403)
            self.assertEqual(self.request('/api/evaluations',headers={'Origin':origin})[0],403)
            self.assertEqual(self.request('/api/trading-return/mcp-test',{},headers={'Origin':origin})[0],403)
            self.assertEqual(self.request('/api/macro-news/series',{},headers={'Origin':origin})[0],403)

    def test_fail_closed_agent_error_and_head_length(self):
        self.indicators.call.side_effect=RuntimeError('test unavailable')
        status,data,_=self.request('/api/trading-return/mcp-test',dict(server='macro-factors-search'))
        self.assertEqual((status,data['rows']),(503,[]))
        status,_,headers=self.request('/',method='HEAD')
        self.assertEqual(status,200);self.assertEqual(headers['Content-Length'],'123')


if __name__ == '__main__':unittest.main()
