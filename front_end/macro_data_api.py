"""Read-only archive views shared by the main server and the live gateway.

These endpoints never start collectors or jobs. Historical model queries keep
their separate frozen snapshot and availability checks.
"""
from urllib.parse import parse_qs

PATHS = frozenset({'/api/macro-factors/catalog', '/api/macro-factors/series', '/api/macro-news/library',
    '/api/macro-news/article', '/api/macro-news/series'})


def read(path, query=''):
    data, status = _read(path, query)
    return dict(data, archive_api_version=2), status


def _read(path, query=''):
    params = parse_qs(query)
    value = lambda key, default='': params.get(key, [default])[0]
    try:
        if path == '/api/macro-factors/catalog':
            from front_end.factor_store import catalog
            return catalog(), 200
        if path == '/api/macro-factors/series':
            from front_end.factor_store import preview
            return preview(value('indicator'),value('start_date','0001-01-01'),value('end_date','9999-12-31'),
                int(value('limit','100')),int(value('offset','0')),value('contract'),value('source')),200
        if path == '/api/macro-news/library':
            from front_end.macro_news_library import catalog
            limit, offset = int(value('limit', '10')), int(value('offset', '0'))
            sort, task = value('sort', 'published'), value('task')
            if not 1 <= limit <= 50 or not 0 <= offset <= 100000 or sort not in {'published', 'oldest', 'updated'} or task not in {'', 'supplements', '03', '08', '09', '11'}:
                raise ValueError('invalid_news_filters')
            return catalog(value('q'), value('source'), value('family'), value('requirement'), sort, limit, offset, task=task), 200
        if path == '/api/macro-news/article':
            from front_end.macro_news_content import read_article
            try:
                return read_article(value('id'), version=value('version') or None), 200
            except (OSError, ValueError, KeyError):
                return {'error': 'Local article body is not available'}, 404
        if path == '/api/macro-news/series':
            from front_end.macro_news import preview
            return preview(value('indicator'), value('start_date', '1900-01-01'), value('end_date', '9999-12-31'),
                int(value('limit', '100')), offset=int(value('offset', '0')), contract=value('contract')), 200
    except (ValueError, TypeError, KeyError):
        return {'error': 'Invalid archive filters, indicator or pagination'}, 400
    raise ValueError('unsupported_archive_path')
