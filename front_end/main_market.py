"""Market / product navigation backed only by real continuous futures.

Each market lists its own instruments. Market navigation never changes an
instrument's actual exchange or family.
"""

from front_end.paths import MACRO_FACTORS_ROOT

from concurrent.futures import ThreadPoolExecutor
import copy
from pathlib import Path

from front_end.continuous_market import ContinuousMarketData, SPECS, utc_now
from front_end.market_data import MarketDataError, aggregate_bars
from env.runtime.trading_sessions import daily_session, session_rules


PERIODS = ('1d', '1w', '1M')
MARKETS = (
    ('CME', 'CME / COMEX', ('WTI', 'GC')),
    ('ICE', 'ICE', ('Brent',)),
    ('SHANGHAI', '上海', ('SC', 'AU')),
)
NAMES = {'WTI': 'WTI 原油', 'Brent': 'Brent 原油',
         'SC': 'SC 原油', 'AU': '沪金', 'GC': 'COMEX 黄金'}


def contract_spec(family):
    return dict(SPECS[family], name=NAMES[family], label='黄金' if family in {'AU', 'GC'} else '原油',
                product='gold' if family in {'AU', 'GC'} else 'oil',
                product_label='黄金' if family in {'AU', 'GC'} else '原油',
                series_type='dominant_continuous', isDemo=False, periods=list(PERIODS))


class MainMarketData:
    def __init__(self, cache_dir=None, ttl_seconds=600):
        self.cache_dir = Path(cache_dir) if cache_dir else MACRO_FACTORS_ROOT / 'market'
        self.continuous_market = ContinuousMarketData(self.cache_dir.parent / 'continuous-market', ttl_seconds)

    def catalog(self):
        markets = []
        for identifier, name, families in MARKETS:
            contracts = [dict(contract_spec(family), marketId=identifier) for family in families]
            markets.append(dict(id=identifier, name=name, label=name, contracts=contracts))
        return dict(families=markets, markets=copy.deepcopy(markets),
                    contracts=[contract_spec(family) for family in SPECS], periods=list(PERIODS))

    def get(self, contract_id, period='1d', refresh=False):
        family = next((key for key, spec in SPECS.items() if spec['id'] == contract_id), None)
        if family is None:
            raise MarketDataError('合约页仅提供原油和黄金主连。', status=404, contract_id=contract_id)
        if period not in PERIODS:
            raise MarketDataError('主连支持日K、周K、月K。', status=400, contract_id=contract_id)
        payload = copy.deepcopy(self.continuous_market.get(family, refresh=refresh))
        payload.pop('raw_response', None)
        payload['contract'] = contract_spec(family)
        payload['session_rules'] = session_rules(family)
        payload['display_timezone'] = 'UTC+8'
        for bar in payload['bars']:
            bar['session'] = daily_session(family, bar['trading_date'])
            bar.setdefault('open_interest', None)
        if period != '1d':
            payload['bars'] = aggregate_bars(payload['bars'], period)
        payload['period'] = period
        return payload

    def refresh_all(self):
        started = utc_now().isoformat()

        def refresh(family):
            spec = SPECS[family]
            result = dict(contract_id=spec['id'], code=spec['code'], period='1d')
            try:
                data = self.get(spec['id'], refresh=True)
                result.update(fetched_at=data['fetched_at'], data_as_of=data['data_as_of'], bars=len(data['bars']))
                if data.get('cache', {}).get('stale'):
                    result.update(status='failed', error=data['cache'].get('error') or '主连刷新失败，保留真实缓存。')
                else:
                    result['status'] = 'updated'
            except Exception as error:
                result.update(status='failed', error=str(error) or type(error).__name__)
            return result

        with ThreadPoolExecutor(max_workers=3) as pool:
            series = list(pool.map(refresh, SPECS))
        failures = [row for row in series if row['status'] == 'failed']
        updated = len(series) - len(failures)
        return dict(started_at=started, finished_at=utc_now().isoformat(),
                    contracts_total=len(series), series_total=len(series),
                    updated=updated, failed=len(failures), contracts_updated=updated,
                    status='success' if not failures else 'partial' if updated else 'failed',
                    series=series, failures=failures)
