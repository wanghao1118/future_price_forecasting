import json
import unittest
from front_end.news_supplyment.public_releases import parse_oilchem_major


class PublicReleaseTests(unittest.TestCase):
    def fixture(self, value='73.07', sample=63, period='20261002-1008'):
        metadata = {'@type':'NewsArticle',
            'headline':'[产能利用率]：国内主营炼厂周度产能利用率数据（20261002-1008）',
            'datePublished':'2026-10-08T16:19:28+08:00'}
        return ('<script type="application/ld+json">'+json.dumps(metadata,ensure_ascii=False)+'</script>'
            f'<div id="article-content">本周（{period}），主营炼厂常减压产能利用率{value}%，'
            f'来源：隆众资讯（上周数据有修正）样本说明：采集国内{sample}家主营炼厂全样本数据。<script>')

    def test_current_week_only_and_revision_is_not_reconstructed(self):
        row = parse_oilchem_major(self.fixture())
        self.assertEqual(row['value'],'73.07')
        self.assertEqual(row['period_end'],'2026-10-08')
        self.assertTrue(row['prior_week_revision_disclosed'])
        self.assertFalse(row['vendor_crosswalk_verified'])
        self.assertNotIn('previous_value',row)

    def test_mismatched_week_sample_and_invalid_percent_rejected(self):
        for kwargs in [dict(sample=154),dict(value='173.07'),dict(period='20260925-1001')]:
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):
                parse_oilchem_major(self.fixture(**kwargs))

    def test_wrong_geography_or_naive_publication_is_rejected(self):
        for text in [self.fixture().replace('国内主营炼厂周度','全国炼厂周度'),
                     self.fixture().replace('T16:19:28+08:00','T16:19:28')]:
            with self.assertRaises(ValueError):parse_oilchem_major(text)
