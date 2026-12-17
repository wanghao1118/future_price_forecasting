"""Source-time arithmetic, ambiguity, and preservation of non-time news facts."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mcp.combined_search_v2.agents.source_time import apply_plan, source_profile, normalize_articles


def article(body="Release on 2026-07-01 at 16:30. Crude stocks fell 2.5 million barrels.", **changes):
    row = {"id": "fixture", "title": "Crude oil inventories", "summary": "", "body": body,
           "source_name": "EIA", "source_url": "https://www.eia.gov/petroleum/",
           "published_at": "2026-07-02T02:00:00Z", "retrieval_source": "local",
           "provided_content_scope": "stored_body", "stored_body_characters": len(body)}
    row.update(changes)
    return row


def mention(text="2026-07-01 at 16:30", local="2026-07-01T16:30:00", **changes):
    row = {"field": "body", "text": text, "occurrence": 1, "status": "resolved", "precision": "minute",
           "local_datetime": local, "timezone": "America/New_York", "timezone_basis": "source_profile",
           "date_basis": "explicit", "date_evidence": local[:10]}
    row.update(changes)
    return row


def plan(*mentions):
    return {"id": "fixture", "mentions": list(mentions)}


class NewsTimeNormalizationTests(unittest.TestCase):
    def test_retry_feedback_preserves_unknown_zone_instead_of_accepting_city_as_zone(self):
        row=article(body='北京10月9日消息，库存有所下降。',source_name='Unknown',
                    source_url='https://example.invalid/news',published_at='2026-10-09T05:57:48Z')
        bad=mention('10月9日','2026-10-09T00:00:00',precision='day',timezone='Asia/Shanghai',
                    timezone_basis='explicit',timezone_evidence='北京',date_evidence='10月9日')
        good=dict(field='body',text='10月9日',occurrence=1,status='unresolved',reason='unknown_timezone')
        prompts=[]
        def caller(model,prompt,**kwargs):
            prompts.append(json.loads(prompt.rsplit('\n',1)[-1]))
            return {'articles':[plan(bad if len(prompts)==1 else good)]}
        with tempfile.TemporaryDirectory() as directory, \
             patch('front_end.trading_return._call_aihub_json',side_effect=caller), \
             patch('mcp.combined_search_v2.review.time.sleep'):
            rows,audit=normalize_articles([row],Path(directory))
        self.assertEqual(prompts[1]['previous_validation_errors'],
                         [{'article_id':'fixture','code':'unverified_explicit_timezone'}])
        self.assertEqual(audit['unresolved_count'],1)
        self.assertIn('unknown_timezone',rows[0]['body'])
        self.assertNotIn('2026-10-09T00:00:00+08:00',rows[0]['body'])

    def test_source_2400_is_next_day_midnight_but_keeps_source_date_binding(self):
        for source_day,next_day in [('2026-08-14','2026-08-15'),('2026-12-31','2027-01-01')]:
            for basis in ('explicit','publication_day'):
                text=source_day+' at 24:00' if basis=='explicit' else '24:00 tonight'
                row=article(body=text,source_name='财联社',source_url='https://www.cls.cn/detail/1',published_at=source_day+'T12:00:00+08:00')
                m=mention(text,next_day+'T00:00:00',timezone='Asia/Shanghai',date_basis=basis,date_evidence=source_day)
                self.assertIn(next_day+'T00:00:00+08:00',apply_plan(row,plan(m))['body'])
                m['local_datetime']=source_day+'T00:00:00'
                with self.assertRaises(ValueError):apply_plan(row,plan(m))
        row=article(body='2026-08-14 at 24:01',source_name='财联社',source_url='https://www.cls.cn/detail/1',published_at='2026-08-14T12:00:00+08:00')
        m=mention(row['body'],'2026-08-15T00:01:00',timezone='Asia/Shanghai',date_evidence='2026-08-14')
        with self.assertRaises(ValueError):apply_plan(row,plan(m))

    def test_weekday_only_evidence_stays_unknown_instead_of_an_invented_calendar_date(self):
        row = article(body='It happened at 6:49 a.m. New York time on Monday.',
                      published_at='2026-03-24T02:25:47Z')
        m = mention('6:49 a.m. New York time on Monday', '2026-03-23T06:49:00',
                    timezone_basis='explicit', timezone_evidence='New York time', date_evidence='Monday')
        with self.assertRaisesRegex(ValueError, 'date_does_not_match_source'):
            apply_plan(row, plan(m))
        unresolved = dict(field='body', text=m['text'], occurrence=1,
                          status='unresolved', reason='insufficient_date')
        output = apply_plan(row, plan(unresolved))
        self.assertIn(m['text'], output['body'])
        self.assertIn('conversion unavailable: insufficient_date', output['body'])
        self.assertNotIn('2026-03-23', output['body'])

    def test_us_source_uses_historical_dst_and_crosses_calendar_day(self):
        for day, expected in [("2026-07-01", "2026-07-02T04:30:00+08:00"),
                              ("2026-12-01", "2026-12-02T05:30:00+08:00")]:
            row = article(body=f"Release on {day} at 16:30. Crude stocks fell 2.5 million barrels.",
                          published_at=day + "T22:00:00Z")
            original = deepcopy(row)
            output = apply_plan(row, plan(mention(day + " at 16:30", day + "T16:30:00")))
            self.assertIn(expected, output["body"])
            self.assertIn("Crude stocks fell 2.5 million barrels.", output["body"])
            self.assertEqual(output["title"], row["title"])
            self.assertEqual(row, original)
            self.assertEqual(output["source_published_at"], row["published_at"])
            self.assertTrue(output["published_at"].endswith("+08:00"))

    def test_explicit_event_zone_overrides_chinese_publisher(self):
        row = article(body="2026年7月1日 10:30 EDT，库存为 2.5 百万桶。", source_name="财联社", source_url="https://www.cls.cn/detail/1")
        m = mention("2026年7月1日 10:30 EDT", "2026-07-01T10:30:00", timezone="-04:00", timezone_basis="explicit",
                    timezone_evidence="EDT", date_evidence="2026年7月1日")
        output = apply_plan(row, plan(m))
        self.assertIn("2026-07-01T22:30:00+08:00", output["body"])
        self.assertIn("库存为 2.5 百万桶。", output["body"])
        m.update(timezone="Asia/Shanghai", timezone_basis="source_profile")
        with self.assertRaisesRegex(ValueError, "overrides_publisher"):
            apply_plan(row, plan(m))

    def test_chinese_source_local_time_is_already_utc8(self):
        row = article(body="2026年7月1日 10:30，库存为 2.5 百万桶。", source_name="财联社", source_url="https://www.cls.cn/detail/1")
        m = mention("2026年7月1日 10:30", "2026-07-01T10:30:00", timezone="Asia/Shanghai", date_evidence="2026年7月1日")
        self.assertIn("2026-07-01T10:30:00+08:00", apply_plan(row, plan(m))["body"])

    def test_global_newswire_has_no_hq_based_timezone(self):
        row = article(body="2026-07-01 at 16:30", source_name="Reuters", source_url="https://www.reuters.com/world/1")
        self.assertIsNone(source_profile(row)["timezone"])
        unresolved = {"field": "body", "text": row["body"], "occurrence": 1, "status": "unresolved", "reason": "unknown_timezone"}
        output = apply_plan(row, plan(unresolved))
        self.assertEqual(output["time_normalization"]["status"], "partial")
        self.assertIn(row["body"] + " [UTC+8 conversion unavailable: unknown_timezone]", output["body"])
        with self.assertRaisesRegex(ValueError, "source_profile"):
            apply_plan(row, plan(mention()))

    def test_domain_suffix_and_ambiguous_abbreviation_do_not_invent_a_zone(self):
        row = article(source_name="Unknown", source_url="https://eia.gov.attacker.invalid/news")
        self.assertIsNone(source_profile(row)["timezone"])
        row = article(body="2026-07-01 at 16:30 CST", source_name="Unknown", source_url="https://example.invalid/news")
        m = mention(row["body"], timezone="Asia/Shanghai", timezone_basis="explicit", timezone_evidence="CST")
        with self.assertRaisesRegex(ValueError, "unverified_explicit_timezone"):
            apply_plan(row, plan(m))

    def test_dst_gap_and_repeated_clock_are_marked_unresolved(self):
        for day, clock, reason in [("2026-03-08", "02:30", "nonexistent_local_time"),
                                   ("2026-11-01", "01:30", "ambiguous_local_time")]:
            text = day + " at " + clock
            row = article(body=text, published_at=day + "T20:00:00Z")
            output = apply_plan(row, plan(mention(text, day + "T" + clock + ":00")))
            self.assertIn(reason, output["body"])
            self.assertEqual(output["time_normalization"]["status"], "partial")

    def test_explicit_offset_can_resolve_repeated_dst_clock(self):
        row = article(body="2026-11-01 at 01:30 EDT", published_at="2026-11-01T20:00:00Z")
        m = mention(row["body"], "2026-11-01T01:30:00", timezone="-04:00", timezone_basis="explicit", timezone_evidence="EDT")
        self.assertIn("2026-11-01T13:30:00+08:00", apply_plan(row, plan(m))["body"])

    def test_date_only_is_a_day_interval_and_never_an_invented_event_clock(self):
        row = article(body="Observed on 2026-07-01.")
        m = mention("2026-07-01", "2026-07-01T00:00:00", precision="day")
        output = apply_plan(row, plan(m))
        self.assertIn("[2026-07-01T12:00:00+08:00, 2026-07-02T12:00:00+08:00)", output["body"])
        self.assertEqual(output["time_normalization"]["mentions"][0]["precision"], "day")

    def test_relative_day_anchors_to_publication_in_source_zone(self):
        row = article(body="Released yesterday at 16:30.", published_at="2026-07-02T02:00:00Z")
        m = mention("yesterday at 16:30", "2026-06-30T16:30:00", date_basis="yesterday")
        output = apply_plan(row, plan(m))
        self.assertIn("2026-07-01T04:30:00+08:00", output["body"])

    def test_month_day_last_year_uses_the_source_publication_year(self):
        row=article(body='The project began on October 21 last year. Output was 2.5 million barrels.',
                    source_name='财联社',source_url='https://www.cls.cn/detail/1',
                    published_at='2026-01-30T08:08:27+08:00')
        m=mention('October 21 last year','2025-10-21T00:00:00',precision='day',
                  timezone='Asia/Shanghai',date_evidence='October 21 last year')
        output=apply_plan(row,plan(m))
        self.assertIn('[2025-10-21T00:00:00+08:00, 2025-10-22T00:00:00+08:00)',output['body'])
        self.assertIn('Output was 2.5 million barrels.',output['body'])
        for wrong in ('2026-10-21T00:00:00','2024-10-21T00:00:00'):
            with self.assertRaisesRegex(ValueError,'date_does_not_match_source'):
                apply_plan(row,plan(dict(m,local_datetime=wrong)))

    def test_unrelated_last_year_text_does_not_change_a_month_day_date(self):
        row=article(body='Last year output rose. The project began on October 21.',
                    published_at='2026-11-01T12:00:00Z')
        m=mention('October 21','2026-10-21T00:00:00',precision='day',date_evidence=row['body'])
        self.assertIn('2026-10-21T12:00:00+08:00',apply_plan(row,plan(m))['body'])
        with self.assertRaisesRegex(ValueError,'date_does_not_match_source'):
            apply_plan(row,plan(dict(m,local_datetime='2025-10-21T00:00:00')))

    def test_incomplete_hallucinated_and_modified_clock_plans_are_rejected(self):
        row = article()
        for p in [plan(), plan(mention("not in source")), plan(mention(local="2026-07-01T17:30:00")),
                  plan(mention(local="2026-07-02T16:30:00")), plan(mention(), mention())]:
            with self.subTest(plan=p), self.assertRaises(ValueError):
                apply_plan(row, p)

    def test_repeated_time_phrase_requires_every_occurrence(self):
        row = article(body="2026-07-01 at 16:30; repeated: 2026-07-01 at 16:30.")
        with self.assertRaisesRegex(ValueError, "unreviewed_time_expression"):
            apply_plan(row, plan(mention()))
        output = apply_plan(row, plan(mention(), mention(occurrence=2)))
        self.assertEqual(output["body"].count("2026-07-02T04:30:00+08:00"), 2)


if __name__ == "__main__":
    unittest.main()
