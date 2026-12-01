from datetime import datetime,timezone
import json
from pathlib import Path
import unittest

from newsdesk import policy_calendar as p
from newsdesk.tests.test_remaining_factors import document

AT=datetime(2026,11,26,7,tzinfo=timezone.utc)


class PolicyCalendarTests(unittest.TestCase):
    def test_live_bls_parser_requires_official_timezone(self):
        page='All times are Eastern Time. Friday, January 9, 2026 08:30 AM Employment Situation for December 2025 Tuesday, January 13, 2026 08:30 AM Consumer Price Index for December 2025'
        n=p.parse_bls_calendar(page,2026,AT)
        self.assertEqual(n['events'][0]['date'],'2026-01-09')
        self.assertEqual(n['events'][1]['kind'],'CPI')
        with self.assertRaises(ValueError):p.parse_bls_calendar(page.replace('Eastern Time','local time'),2026,AT)

    def test_statement_uses_decision_not_dissent(self):
        doc='<p>For release at 2:00 p.m. EDT</p><p>The Committee decided to maintain the target range for the federal funds rate at 3-3/4 to 4 percent.</p><p>A dissenter preferred to lower the range.</p>'
        n=p.statement(doc,'2026-10-28');self.assertEqual(n['action'],'maintain');self.assertEqual(n['close'],3.875)
        self.assertEqual(n['published_at'],'2026-10-28T18:00:00+00:00')

    def test_unicode_fraction_and_winter_release(self):
        doc='<p>For release at 2:00 p.m. EST</p><p>The Committee decided to lower the target range for the federal funds rate by 1/4 percentage point to 3‑1/2 to 3‑3/4 percent.</p>'
        n=p.statement(doc,'2026-01-28');self.assertEqual(n['lower'],3.5);self.assertEqual(n['published_at'],'2026-01-28T19:00:00+00:00')

    def test_timezone_conflict_is_rejected(self):
        doc='<p>For release at 2:00 p.m. EST</p><p>The target range for the federal funds rate at 3 to 4 percent.</p>'
        with self.assertRaises(ValueError):p.statement(doc,'2026-07-29')

    def test_shaded_meetings_are_not_split_at_nested_month(self):
        doc='<h4>2026 FOMC Meetings</h4><div class="fomc-meeting--shaded row fomc-meeting"><div class="fomc-meeting--shaded fomc-meeting__month">March</div><div class="fomc-meeting__date">17-18*</div><a href="/newsevents/pressreleases/monetary20260318a.htm">HTML</a></div>'
        n=p.meetings(doc);self.assertEqual(len(n),1);self.assertEqual(n[0]['date'],'2026-03-18')

    def calendar(self):
        snapshot=json.loads((Path(p.__file__).parent/'source_calendars/bls-2026.json').read_text())
        fed='<h4>2026 FOMC Meetings</h4><div class="row fomc-meeting"><div class="fomc-meeting__month">December</div><div class="fomc-meeting__date">8-9*</div></div>'
        rows=[dict(name='美国12月联邦基金利率目标上限(%)',region='美国',date='2026/12/10',time='03:00',current_value='999')]
        raw=dict(bls_snapshot=snapshot,bls=dict(error='blocked'),fed=document(fed,p.FED_URL),batches=[dict(arguments=dict(start_date='2026-12-01',end_date='2026-12-31'),response=dict(content=[dict(text=json.dumps(dict(status='success',result=rows)))]))])
        return p.normalize_calendar(raw,AT)

    def test_calendar_handles_dst_and_does_not_publish_future_values(self):
        n=self.calendar();cpi=[e for e in n['events'] if e['kind']=='CPI']
        self.assertEqual(cpi[0]['scheduled_at'],'2026-01-13T13:30:00+00:00')
        self.assertEqual(cpi[6]['scheduled_at'],'2026-07-14T12:30:00+00:00')
        self.assertTrue(all('current_value' not in e and 'actual' not in e for e in n['events']))
        self.assertEqual(n['coverage']['counts'],dict(CPI=12,NFP=12,FOMC=1))

    def test_holding_window_counts_any_event_once(self):
        n=self.calendar();w=p.assess_window(n,'2026-12-10')
        self.assertEqual(w['threshold_increment'],1);self.assertEqual(w['events'][0]['kind'],'FOMC')
        self.assertEqual(w['cutoff_at'],'2026-12-09T12:30:00+00:00')

    def test_friday_night_is_monday_au_trading_date(self):
        w=p.assess_window(self.calendar(),'2026-12-07')
        self.assertEqual(w['entry_at'],'2026-12-04T13:00:00+00:00')
        self.assertEqual(w['events'][0]['kind'],'NFP')

    def test_event_after_exit_does_not_raise_threshold(self):
        w=p.assess_window(self.calendar(),'2026-12-04')
        self.assertEqual(w['events'],[]);self.assertEqual(w['threshold_increment'],0)

    def test_unverified_meeting_time_does_not_become_no_event(self):
        n=self.calendar();n['pending_events']=[dict(date='2026-12-03')]
        w=p.assess_window(n,'2026-12-04')
        self.assertIsNone(w['threshold_increment']);self.assertFalse(w['calendar_coverage_complete'])

    def test_weekend_is_rejected(self):
        with self.assertRaises(ValueError):p.assess_window(self.calendar(),'2026-12-05')


if __name__=='__main__':unittest.main()
