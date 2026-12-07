"""Exchange identity and independently checked settlement backfills."""
import csv
from datetime import date
import io
import json
import unittest
from unittest.mock import patch
import zipfile

from . import collect as c
from .exchange_fixes import parse_ice_final_zip, verified_wti_backfills


class ExchangeFixTests(unittest.TestCase):
    def archive(self, changes=None, duplicate=False):
        rows = [['10','R','5','20261202','F'], ['20','I','IPE','F'],
                ['30','BRN','Brent Crude Future','','IPE','USD'],
                ['40','B','F','B-Brent Crude Future','USD','100','1','10','1','0','0','1161','2'],
                ['50','20270200','1','.3','.2','1','20270200'], ['60','0','F','1','9533'],
                ['50','20270300','1','.3','.2','1','20270300'], ['60','0','F','1','9266']]
        for row, column, value in changes or []:
            rows[row][column] = value
        if duplicate:
            rows += rows[-2:]
        text = io.StringIO(); csv.writer(text).writerows(rows)
        result = io.BytesIO()
        with zipfile.ZipFile(result, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('IPE1202F.csv', text.getvalue())
        return result.getvalue()

    def test_final_prices_use_exact_month_and_tick_denominator(self):
        rows = parse_ice_final_zip(self.archive(), date(2026,12,2))
        self.assertEqual(rows['2027-02']['settlement'], '95.33')
        self.assertEqual(rows['2027-03']['settlement'], '92.66')
        self.assertEqual(rows['2027-02']['contract'], 'BRN202702.ICE')

    def test_rejects_wrong_day_early_file_commodity_currency_and_scale(self):
        for changes in [[(0,3,'20261201')], [(0,4,'E')], [(2,2,'Another future')],
                        [(3,4,'EUR')], [(3,5,'10')], [(5,4,'95.33')]]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                parse_ice_final_zip(self.archive(changes), date(2026,12,2))
        with self.assertRaisesRegex(ValueError,'duplicate'):
            parse_ice_final_zip(self.archive(duplicate=True), date(2026,12,2))

    def backfill(self, headline=None, published='2026-11-24T19:30:44Z', change='1.63', contract='CLF27.NYMEX'):
        article = {'@type':'NewsArticle', 'publisher':{'name':'FinancialJuice'}, 'datePublished':published,
                   'headline': headline or 'NYMEX WTI crude Jan. futures settle at $82.05 a barrel, up $1.88, 2.35%'}
        raw = {'url':'https://beta.financialjuice.com/news/test',
               'body':('<script type="application/ld+json">'+json.dumps(article)+'</script>').encode()}
        report = dict(tradeDate='11/25/2026',dsHeader='Crude Oil Future',reportType='Final',
                      settlements=[dict(month='JAN 27',settle='83.68',change=change),dict(month='Total')])
        job = {'verified_news_backfills':[dict(contract=contract,trading_day='2026-11-24',
                                              next_official_day='2026-11-25',url=raw['url'])]}
        with patch.object(c,'http',return_value=raw):
            return verified_wti_backfills(job, {'2026-11-25':{'body':json.dumps(report).encode()}}, c)

    def test_backfill_requires_matching_official_month_and_implied_prior_price(self):
        rows, _ = self.backfill()
        self.assertEqual(rows[0]['settlement'],'82.05')
        self.assertEqual(rows[0]['record_origin'],'FinancialJuice_crosschecked_to_CME')
        for arguments in [dict(change='1.62'),dict(contract='CLF28.NYMEX'),
                          dict(published='2026-11-23T19:30:44Z'),
                          dict(headline='NYMEX WTI crude Feb. futures settle at $82.05 a barrel, up $1.88, 2.35%')]:
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                self.backfill(**arguments)


if __name__ == '__main__':
    unittest.main()
