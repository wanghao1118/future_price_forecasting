import unittest

from ops.sync_forward_routes import update_routes


class ForwardRouteSyncTests(unittest.TestCase):
    def test_sync_preserves_host_integrations_and_is_idempotent(self):
        source = ("STATIC_PATHS = {'/'}\nAPI_PATHS = {'/api/news'}\n"
                  "API_PATTERNS = ()\nMUTATION_PATHS = {'/api/trading-return/mcp-test'}\n"
                  "def forward_other_app(): return 'keep me'\n")
        desired = dict(STATIC_PATHS=['/', '/macro-news.js'], API_PATHS=['/api/news', '/api/indicators/g8'])
        updated, additions = update_routes(source, desired)
        self.assertEqual(additions['API_PATHS'], ['/api/indicators/g8'])
        namespace = {}
        exec(updated, namespace)
        self.assertEqual(namespace['API_PATHS'], set(desired['API_PATHS']))
        self.assertEqual(namespace['MUTATION_PATHS'], {'/api/trading-return/mcp-test'})
        self.assertEqual(namespace['forward_other_app'](), 'keep me')
        self.assertEqual(update_routes(updated, desired)[0], updated)


if __name__ == '__main__':
    unittest.main()
