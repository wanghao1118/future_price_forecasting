import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from . import cl_official as cl

DAY = date(2026,12,14)


def response():
    months = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
    rows = [dict(month=months['FGHJKMNQUVXZ'.index(code[2])]+' '+code[3:5],
                 settle='66.77', last='77.99', volume='0', openInterest='0') for code in sorted(cl.listed(DAY))]
    return dict(reportType='Final', tradeDate='12/14/2026', dsHeader='Crude Oil Future',
                settlements=rows+[{'month':'Total'}])


def raw(obj):
    return json.dumps(obj).encode()


class OfficialTest(unittest.TestCase):
    def test_reject_wrong_day_product_and_missing_contracts(self):
        base = response()
        for change in [dict(reportType='Preliminary'),dict(dsHeader='Crude Oil Options'),
                       dict(tradeDate='12/11/2026'),dict(settlements=base['settlements'][1:]),
                       dict(settlements=base['settlements'][:-1]),dict(settlements=base['settlements'][:1]+base['settlements'])]:
            with self.assertRaises(ValueError):
                cl.parse(raw(dict(base,**change)),DAY)
        self.assertFalse(cl.parse(raw(dict(base,settlements=[],empty=True)),DAY))

    def test_month_specific_only_and_timing(self):
        with TemporaryDirectory() as tmp:
            ds = DAY.isoformat()
            table = cl.get_final(DAY,raw(response()),Path(tmp))
            rows, refs = cl.additions({ds:table},{})
            self.assertEqual(len(rows),134)
            self.assertEqual(len(refs),1)
            self.assertTrue(all(r['settlement']=='66.77' and r['official_exchange_original']
                                and r['factor_fields']==['settlement'] for r in rows))
            self.assertEqual(rows[0]['published_at'],'2026-12-16T13:59:59+08:00')
            have = {(ds,r['contract']):{Decimal('66.77')} for r in rows}
            self.assertEqual(cl.additions({ds:table},have),([],[]))
            have[ds,'CLF27.NYMEX']={Decimal('77')}
            with self.assertRaisesRegex(ValueError,'conflicting_cme_value'):
                cl.additions({ds:table},have)
            Path(refs[0]['path']).write_text('{}')
            with self.assertRaisesRegex(ValueError,'damaged_cme_evidence'):
                cl.read(table)

    def test_retries_without_overwriting(self):
        with TemporaryDirectory() as tmp, patch.object(cl,'ARCHIVE',Path(tmp)/'data'):
            folder=Path(tmp)
            item=folder/'2026-12-14.json'
            item.write_bytes(raw(dict(response(),empty=True,settlements=[])))
            self.assertEqual(cl.collect(DAY,folder,fetch=False),({},{},['2026-12-14']))
            item.write_bytes(raw(response()))
            tables,errors,empty=cl.collect(DAY,folder,fetch=False)
            self.assertEqual((len(tables),errors,empty),(1,{},[]))
            changed=response()
            changed['settlements'][0]['settle']='66.88'
            item.write_bytes(raw(changed))
            current,errors,_=cl.collect(DAY,folder,fetch=False)
            self.assertEqual(tables,current)
            self.assertIn('conflicting_final',errors['2026-12-14'])
            self.assertEqual(len(list((cl.ARCHIVE/'raw').glob('*/*.json'))),3)
