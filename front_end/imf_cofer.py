"""Current-vintage global USD reserve share from the IMF SDMX 3.0 API."""

import calendar
import csv
from datetime import date
import hashlib
import io
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


URL = 'https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.STA/COFER/7.0.1/G001.AFXRA.CI_USD.SHRO_PT.Q'
MEDIA_TYPE = 'application/vnd.sdmx.data+csv;version=2.0.0'
IDENTITY = dict(STRUCTURE_ID='IMF.STA:COFER(7.0.1)', COUNTRY='G001', INDICATOR='AFXRA',
                FXR_CURRENCY='CI_USD', TYPE_OF_TRANSFORMATION='SHRO_PT', FREQUENCY='Q', UNIT='PT', SCALE='0')


def fetch():
    try:
        with urlopen(Request(URL, headers={'Accept': MEDIA_TYPE, 'User-Agent': 'FutureSignal/1.0'}), timeout=25) as response:
            content = response.read(2_000_001)
        if len(content) > 2_000_000:
            raise ValueError('cofer_response_too_large')
        return dict(source_url=URL, media_type=MEDIA_TYPE, identity=dict(IDENTITY),
                    csv_sha256=hashlib.sha256(content).hexdigest(), csv_text=content.decode('utf-8-sig'))
    except (HTTPError, URLError, OSError, UnicodeError, ValueError):
        raise RuntimeError('imf_cofer_download_failed') from None


def observations(raw):
    if raw.get('source_url') != URL or raw.get('identity') != IDENTITY:
        raise ValueError('unverified_cofer_identity')
    text = raw.get('csv_text', '')
    # The server supplies UTF-8 CSV without a BOM. Preserve byte integrity.
    if not isinstance(text, str) or hashlib.sha256(text.encode()).hexdigest() != raw.get('csv_sha256'):
        raise ValueError('cofer_csv_hash_mismatch')
    reader = csv.DictReader(io.StringIO(text))
    if not set(IDENTITY) | {'TIME_PERIOD', 'OBS_VALUE'} <= set(reader.fieldnames or []):
        raise ValueError('cofer_csv_schema_changed')
    result = []
    for row in reader:
        if any(row.get(key) != value for key, value in IDENTITY.items()):
            raise ValueError('wrong_cofer_series_or_scale')
        match = re.fullmatch(r'(\d{4})-Q([1-4])', row.get('TIME_PERIOD', ''))
        if not match:
            raise ValueError('invalid_cofer_quarter')
        year, quarter = map(int, match.groups())
        month = quarter * 3
        result.append(dict(indicator_name='COFER_USD_SHARE', unit='%', value=row['OBS_VALUE'],
            end_date=date(year, month, calendar.monthrange(year, month)[1]).isoformat(), publish_date=None,
            info_source='国际货币基金组织 IMF · COFER 7.0.1'))
    if not result:
        raise ValueError('empty_cofer_response')
    return result
