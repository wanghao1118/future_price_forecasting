"""Read the NY Fed's daily ACMTP10 column, never its monthly chart series."""

import base64
from datetime import datetime
import hashlib
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


URL = 'https://www.newyorkfed.org/medialibrary/media/research/data_indicators/ACMTermPremium.xls'
PAGE = 'https://www.newyorkfed.org/research/data_indicators/term-premia-tabs'
MAX_BYTES = 25_000_000


def fetch():
    try:
        with urlopen(Request(URL, headers={'User-Agent': 'FutureSignal/1.0'}), timeout=25) as response:
            content = response.read(MAX_BYTES + 1)
            final_url = response.geturl()
        if len(content) > MAX_BYTES or not content.startswith(bytes.fromhex('d0cf11e0a1b11ae1')):
            raise ValueError('invalid_acm_workbook')
        if final_url.split('?')[0] != URL:
            raise ValueError('unexpected_acm_source')
        return dict(source_url=URL, sheet='ACM Daily', column='ACMTP10',
                    file_sha256=hashlib.sha256(content).hexdigest(),
                    file_base64=base64.b64encode(content).decode('ascii'))
    except (HTTPError, URLError, OSError, ValueError):
        raise RuntimeError('nyfed_acm_download_failed') from None


def observations(raw):
    if raw.get('source_url') != URL or raw.get('sheet') != 'ACM Daily' or raw.get('column') != 'ACMTP10':
        raise ValueError('wrong_acm_series')
    try:
        content = base64.b64decode(raw['file_base64'], validate=True)
    except (KeyError, TypeError, ValueError):
        raise ValueError('invalid_acm_file_encoding') from None
    if len(content) > MAX_BYTES or hashlib.sha256(content).hexdigest() != raw.get('file_sha256'):
        raise ValueError('acm_file_hash_mismatch')
    try:
        import xlrd
    except ImportError:
        raise RuntimeError('acm_xls_reader_unavailable') from None
    try:
        book = xlrd.open_workbook(file_contents=content, on_demand=True)
        sheet = book.sheet_by_name('ACM Daily')
        header = [str(value).strip() for value in sheet.row_values(0)]
        if header.count('DATE') != 1 or header.count('ACMTP10') != 1:
            raise ValueError('acm_daily_schema_changed')
        date_column, value_column = header.index('DATE'), header.index('ACMTP10')
        result = []
        for index in range(1, sheet.nrows):
            stamp = sheet.cell_value(index, date_column)
            try:
                if isinstance(stamp, (int, float)):
                    stamp = xlrd.xldate_as_datetime(stamp, book.datemode).date().isoformat()
                else:
                    stamp = datetime.strptime(stamp, '%d-%b-%Y').date().isoformat()
            except (ValueError, TypeError, OverflowError):
                continue
            result.append(dict(indicator_name='ACMTP10', end_date=stamp,
                               value=sheet.cell_value(index, value_column), unit='%',
                               info_source='Federal Reserve Bank of New York', publish_date=None))
        book.release_resources()
        return result
    except (xlrd.XLRDError, IndexError):
        raise ValueError('invalid_acm_daily_sheet') from None
