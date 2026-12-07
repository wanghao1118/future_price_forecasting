"""Release schedules and point-in-time checks must fail conservatively."""
import unittest
import json
from pathlib import Path
import sqlite3
import tempfile
from unittest.mock import patch
from . import collect as c
from front_end.translate_news import source_digest, VERSION
from .time_audit import parse_eia_calendar, publisher_eia_time, admit_at, news_fact_match


class TimeAuditTests(unittest.TestCase):
    def test_eia_holiday_and_summer_winter_utc(self):
        html='10:30 a.m. eastern time on Wednesday All times are eastern'
        html+='<table><tr>'+''.join('<th>'+s+'</th>' for s in ['Data for the week ending','Alternate release date','Release day','Release time','Holiday'])+'</tr>'
        html+='<tr><th>November 6, 2026</th><td>November 12, 2026</td><td>Thursday</td><td>12:00 p.m.</td><td>Veterans Day</td></tr></table>'
        rows={r['period_end']:r for r in parse_eia_calendar(html,2026)}
        self.assertEqual(rows['2026-11-06']['scheduled_release_utc'],'2026-11-12T17:00:00+00:00')
        self.assertEqual(rows['2026-07-10']['scheduled_release_utc'],'2026-07-15T14:30:00+00:00')
        self.assertEqual(rows['2026-11-27']['scheduled_release_utc'],'2026-12-02T15:30:00+00:00')
        self.assertFalse(rows['2026-11-27']['actual_first_availability_verified'])

    def test_publication_timestamp_cannot_override_later_capture_or_translation(self):
        capture=dict(available_at='2026-12-03T10:00:00Z',first_observed_at='2026-12-03T10:00:00Z',
                     publisher_reported_release_at='2026-12-02T10:30:00-05:00')
        self.assertFalse(admit_at(capture,'2026-12-02T20:00:00Z')['admitted'])
        self.assertTrue(admit_at(capture,'2026-12-03T10:01:00Z')['admitted'])
        self.assertFalse(admit_at(capture,'2026-12-03T10:01:00Z',dict(translation_available_at='2026-12-03T10:02:00Z'))['admitted'])
        with self.assertRaisesRegex(ValueError,'timezone_required'):
            admit_at(capture,'2026-12-03T10:01:00')

    def payload(self):
        payload=dict(id='x',title='美国上周EIA原油库存增加329万桶',source_name='publisher',source_url='https://example.org',
            published_at='2026-12-02T23:30:26+08:00',collected_at='2026-12-03T00:44:53+08:00',origin_status='identified',
            ingestion=dict(timezone_status='verified_epoch'),translations={'en':dict(status='completed',model='deepseek-v4-pro',
            translated_at='2026-12-03T02:36:49Z',fields=dict(title='EIA crude oil inventories rose by 3.29 million barrels'))})
        payload['translations']['en'].update(version=VERSION,source_sha256=source_digest(payload))
        return payload

    def test_news_actual_rounding_time_and_origin_checks(self):
        payload=self.payload()
        release=publisher_eia_time(dict(release_date='2026-12-02',release_time='10:30 am'))
        result=news_fact_match(payload,'2026-11-27',release,'3287')
        self.assertEqual(result['period_end'],'2026-11-27')
        for changes in [dict(title='预计美国上周EIA原油库存增加329万桶'),dict(title='美国上周EIA原油库存增加330万桶'),
                        dict(published_at='2026-12-02T23:29:59+08:00'),dict(origin_status='unknown'),dict(body='edited after translation')]:
            with self.subTest(changes=changes):
                self.assertIsNone(news_fact_match(dict(payload,**changes),'2026-11-27',release,'3287'))

    def test_readonly_news_collection_requires_original_raw_hash(self):
        from .time_audit import collect_news_evidence
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'data').mkdir();(root/'news_supplyment').mkdir()
            proof=root/'data/raw.json';proof.write_bytes(b'{"original":"eia"}')
            payload=self.payload();payload['ingestion'].update(publication_raw_path=str(proof),publication_raw_sha256=c.sha(proof.read_bytes()))
            with sqlite3.connect(root/'data/news.sqlite3') as db:
                db.execute('create table news(payload text)');db.execute('insert into news values(?)',(json.dumps(payload),))
            eia=dict(period='2026-11-27',source_release_date='2026-12-02',source_release_time='10:30 am',
                     data=dict(source_reported_change='3287'),raw=[])
            job=dict(id='news',family='WTI',source_label='test',folder='news')
            with patch.object(c,'ROOT',root/'news_supplyment'),patch.object(c,'collect_eia',return_value=[eia]):
                with patch.object(c,'now',return_value='2026-12-03T10:00:00+00:00'):
                    entry=collect_news_evidence(job,c)[0]
                    path,_=c.store_capture(c.ROOT,entry,{})
                    c.atomic_json(c.ROOT/'latest_manifest.json',dict(jobs=dict(news=dict(files=[path]))))
                with patch.object(c,'now',return_value='2026-12-03T11:00:00+00:00'):
                    rows=collect_news_evidence(job,c)[0]['data']['records']
                self.assertEqual(len(rows),1)
                self.assertEqual(rows[0]['first_observed_at'],'2026-12-03T10:00:00+00:00')
                proof.write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError,'no_time_and_fact_checked'):
                    collect_news_evidence(job,c)


if __name__=='__main__':unittest.main()
