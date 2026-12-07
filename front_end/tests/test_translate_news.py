import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from front_end.translate_news import (MODEL, VERSION, connect_cache, digest, english_view,
                                    materialize, missing_numbers, source_digest, split_long_text, validate_output)
from front_end.news_archive import NewsArchive
from mcp.local_search.service import LocalNewsSearch
from front_end.tests.test_retrieval_cutoff_gate import article, question


class TranslationTests(unittest.TestCase):
    def test_numeric_guard_handles_scale_ranges_named_dates_and_rejects_changed_figures(self):
        for source, english in [('锂价7—10万元/吨', 'Lithium price RMB 70,000–100,000 per tonne'),
                                ('12月3日增长34%', 'December 3 growth of 34%'),
                                ('库存下降350万桶', 'Inventories fell by 3.5 million barrels'),
                                ('产量500多万吨', 'Output of more than 5 million tonnes'),
                                ('350万桶增幅', 'A 3.5-million-barrel increase'),
                                ('震源深度10千米', 'Focal depth of 10 kilometers'),
                                ('375兆瓦算力', '375 megawatts of computing capacity'),
                                ('利用率上升0.3个百分点', 'Utilization rose 0.3 percentage points'),
                                ('占10%—20%', 'Accounts for 10–20%'),
                                ('占20%', 'Twenty percent'),
                                ('估值处于43%分位', 'Valuation is at the 43rd percentile'),
                                ('13个亿吨级油田', '13 oilfields with reserves of 100 million tonnes'),
                                ('日租金翻了3倍', 'Daily rent tripled'),
                                ('预订量同比增长6倍', 'Bookings rose sixfold year-on-year'),
                                ('约20–30亿美元/月', 'About $2–3 billion per month'),
                                ('9000至1万', '9,000 to 10,000'),
                                ('第500万辆汽车', 'The 5-millionth vehicle'),
                                ('5000万像素产品', '50-megapixel products'),
                                ('营收涨了6成', 'Revenue grew 60%'),
                                ('成交价1亿9040万美元', 'Sold for $190.4 million'),
                                ('5、5、10、5亿元', '500 million, 500 million, 1 billion, and 500 million yuan'),
                                ('0.2万桶', '0.2 ten-thousand barrels'),
                                ('1401879亿元', '1,401,879 hundred-million yuan'),
                                ('零跑汽车26年三季报', 'Leapmotor Q3 2026 results'),
                                ('1.4月6日市场动向', '1. Market developments on April 6'),
                                ('2026.05.17', 'May 17, 2026'),
                                ('1144188千升', '1,144,188 kiloliters'),
                                ('30至40百分位', '30th to 40th percentiles'),
                                ('损失6000万 64岁市民', 'Loss of 60 million; 64-year-old resident'),
                                ('为21家企业融资', 'Financing for twenty-one companies')]:
            self.assertEqual(missing_numbers(source, english), [])
        self.assertEqual(missing_numbers('GMV增长34%', 'GMV increased 26%'), ['34'])
        self.assertEqual(missing_numbers('净增329', 'Net increase of 3.29 million'), ['329'])
        self.assertEqual(missing_numbers('营收5320', 'Revenue of 5320 million'), ['5320'])
        self.assertEqual(missing_numbers('库存350万', 'Inventories of 350 million'), ['350'])
        self.assertEqual(missing_numbers('第100万辆汽车', 'The 5-millionth vehicle'), ['100'])
        self.assertEqual(missing_numbers('环比下降1.7%', 'Down 1.7 percentage points'), ['1.7'])
        self.assertEqual(missing_numbers('0.2万桶', '0.2 thousand barrels'), ['0.2'])

    def test_long_text_splitting_preserves_every_source_character(self):
        source = ('财政报告。' * 1500 + '\n') * 3
        chunks = split_long_text(source)
        self.assertEqual(''.join(chunks), source)
        self.assertTrue(all(0 < len(chunk) <= 4500 for chunk in chunks))

    def test_incomplete_or_non_english_provider_output_is_rejected(self):
        for output, finish in [('{"0":"Gold"}', 'length'), ('{}', 'stop'),
                               ('{"0":"黄金"}', 'stop'), ('{"0":""}', 'stop')]:
            with self.subTest(output=output, finish=finish), self.assertRaises(ValueError):
                validate_output({'0': '黄金'}, output, finish)

    def test_materialization_preserves_originals_timestamps_and_rejects_stale_translation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'news.sqlite3'
            item = dict(article('gold'), title='黄金需求', body='黄金需求增加', summary='需求上升')
            raw = json.dumps(item, ensure_ascii=False)
            with sqlite3.connect(path) as db:
                db.execute('CREATE TABLE news (id TEXT PRIMARY KEY,payload TEXT,updated_at TEXT)')
                db.execute('CREATE TABLE metadata (key TEXT PRIMARY KEY,value TEXT)')
                db.execute('INSERT INTO news VALUES (?,?,?)', ('gold', raw, 'original-time'))
            cache = connect_cache(Path(tmp) / 'cache.sqlite3')
            pairs = [('黄金需求', 'Gold demand'), ('黄金需求增加', 'Gold demand increased'),
                     ('需求上升', 'Demand rose')]
            with cache:
                cache.executemany('INSERT INTO segments VALUES (?,?,?,?,?,?)', [
                    (digest(zh), zh, en, '2026-12-03T00:00:00Z', MODEL, VERSION) for zh, en in pairs])
            result = materialize(path, cache)
            self.assertEqual(result['completed'], 1)
            with sqlite3.connect(path) as db:
                stored, stamp = db.execute('SELECT payload,updated_at FROM news').fetchone()
            stored = json.loads(stored)
            self.assertEqual(stamp, 'original-time')
            self.assertEqual({key: stored[key] for key in item}, item)
            self.assertEqual(stored['translations']['en']['source_sha256'], source_digest(item))
            archive = NewsArchive(path)
            self.assertEqual(archive.public_item(archive.snapshot()[0][0])['title'], 'Gold demand')
            self.assertEqual(archive.all()[0]['body'], 'Gold demand increased')
            self.assertEqual(archive.snapshot()[0][0]['body'], '黄金需求增加')
            case = dict(question(), news_scope='shared_archive')
            recalled = LocalNewsSearch(case, archive.all(), Path(tmp) / 'audit').search('Gold')
            self.assertEqual(recalled['returned_count'], 1)
            self.assertEqual(recalled['articles'][0]['content_language'], 'en')
            chinese = LocalNewsSearch(case, archive.all(), Path(tmp) / 'chinese-audit').search('黄金')
            self.assertEqual(chinese['returned_count'], 0)
            self.assertEqual(chinese['error']['code'], 'keywords_must_be_english')
            self.assertNotIn('_original_search_text', recalled['articles'][0])
            from front_end.trading_return import _public_articles
            self.assertEqual(_public_articles(recalled['articles'])[0]['content_translation']['model'], MODEL)
            self.assertEqual(materialize(path, cache).get('written', 0), 0)
            stored['body'] = '正文已更新'
            self.assertEqual(english_view(stored)['body'], '正文已更新')
            cache.close()


if __name__ == '__main__':
    unittest.main()
