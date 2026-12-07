from copy import deepcopy
from datetime import date,timedelta
import json
import unittest

from bmk.benchmark import _digest,_time_windows
from front_end.gc_history import build_history_payload,validate_history
from env.runtime.trading_v3_data import validate,PROTOCOL


def fixture():
    lines=[]
    day=date(2026,7,1)
    while day<=date(2026,8,10):
        if day.weekday()<5:
            opening=4000+len(lines)
            closing=opening+(len(lines)%5)-2
            lines.append(f'{day},{opening},{closing},{opening+5},{opening-5},100')
        day+=timedelta(days=1)
    raw=dict(rc=0,data=dict(code='GC26Z',market=101,name='COMEX黄金2612',klines=lines))
    cells=next(line.split(',') for line in lines if line.startswith('2026-08-03,'))
    q=dict(case_id='test-gc-only',family='GC',contract_code='GC00Y',input_date='2026-08-03',
           target_date='2026-08-04',current_bar=dict(open=float(cells[1]),close=float(cells[2]),
                high=float(cells[3]),low=float(cells[4])),time_windows=_time_windows(
                    dict(familyId='GC',code='GC00Y',exchange='COMEX'),'2026-08-03','2026-08-04'))
    ds=dict(manifest=dict(sha256='a'*64),questions=[q],labels={'test-gc-only':dict(close=0)})
    host=dict(protocol=PROTOCOL,dataset_sha256='a'*64,cases={'test-gc-only':dict(known={},settlement={},
              simulation=dict(account_currency='USD'),sources=['synthetic-test-only'])})
    source=dict(url='https://example.test/GC26Z',raw_sha256='test-only',retrieved_at='2026-11-26')
    return raw,ds,host,source


class GCHistoryTest(unittest.TestCase):
    def test_twenty_single_month_samples_are_frozen_strictly_before_cutoff(self):
        raw,ds,host,source=fixture()
        payload,report=build_history_payload(ds,host,json.dumps(raw),'GC26Z',source)
        entry=payload['cases']['test-gc-only'];known=entry['known'];history=known['history']
        self.assertEqual(len(history),20)
        self.assertEqual({r['contract_code'] for r in history},{'GCZ26'})
        self.assertEqual((history[0]['date'],history[-1]['date']),('2026-07-06','2026-07-31'))
        self.assertEqual(entry['known_at'],'2026-07-31T21:30:00Z')
        self.assertGreater(report['checks'][0]['stddev'],0)
        self.assertEqual(host['cases']['test-gc-only']['known'],{})
        installed=deepcopy(payload)
        installed.pop('dataset_sha256')
        installed['dataset_snapshot_sha256']=_digest(ds)
        run=dict(dataset_snapshot_sha256=_digest(ds))
        from unittest.mock import patch
        with patch('env.runtime.evaluation.retrieval_metadata',return_value={'cutoff_utc':'2026-08-03T21:30:00Z'}):
            self.assertEqual(validate(installed,run,ds),installed)

    def test_target_label_and_future_ohlc_do_not_enter_history_or_mapping(self):
        raw,ds,host,source=fixture()
        original,_=build_history_payload(ds,host,json.dumps(raw),'GC26Z',source)
        ds['labels']['test-gc-only']['close']=999999
        raw['data']['klines']=[line if line[:10]<='2026-08-03' else
            line[:10]+',9000,9100,9200,8900,999999' for line in raw['data']['klines']]
        updated,_=build_history_payload(ds,host,json.dumps(raw),'GC26Z',source)
        self.assertEqual(original['cases']['test-gc-only']['known'],updated['cases']['test-gc-only']['known'])

    def test_missing_sample_and_wrong_mapping_fail_before_publication(self):
        raw,ds,host,source=fixture()
        raw['data']['klines']=[line for line in raw['data']['klines'] if not line.startswith('2026-07-20,')]
        with self.assertRaisesRegex(ValueError,'缺口'):
            build_history_payload(ds,host,json.dumps(raw),'GC26Z',source)
        raw,ds,host,source=fixture()
        ds['questions'][0]['current_bar']['close']+=1
        with self.assertRaisesRegex(ValueError,'不能与具体月份合约对应'):
            build_history_payload(ds,host,json.dumps(raw),'GC26Z',source)
        with self.assertRaisesRegex(ValueError,'不能使用主连'):
            build_history_payload(ds,host,json.dumps(raw),'GC00Y',source)

    def test_future_duplicate_other_month_and_tampered_samples_are_rejected(self):
        raw,ds,host,source=fixture()
        payload,_=build_history_payload(ds,host,json.dumps(raw),'GC26Z',source)
        base=payload['cases']['test-gc-only']['known'];q=ds['questions'][0];cutoff='2026-08-03T21:30:00Z'
        for key,value,pattern in [('available_at',cutoff,'截止点'),('date','2026-08-04','未来'),
                                  ('contract_code','GCV26','其他月份')]:
            known=deepcopy(base);known['history'][0][key]=value;known['history_sha256']=_digest(known['history'])
            with self.assertRaisesRegex(ValueError,pattern):validate_history(q,known,cutoff)
        known=deepcopy(base);known['history'][1]=deepcopy(known['history'][0]);known['history_sha256']=_digest(known['history'])
        with self.assertRaisesRegex(ValueError,'重复'):validate_history(q,known,cutoff)
        known=deepcopy(base);known['history'][0]['exit']+=1
        with self.assertRaisesRegex(ValueError,'哈希'):validate_history(q,known,cutoff)
        known=deepcopy(base);known['history'][0]['available_at']='2026-07-01T00:00:00Z'
        known['history_sha256']=_digest(known['history'])
        with self.assertRaisesRegex(ValueError,'交易所日历'):validate_history(q,known,cutoff)


if __name__=='__main__':unittest.main()
