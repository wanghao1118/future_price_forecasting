"""Capture original public Oilchem releases found during the 2026 gap audit.

Run under the same exclusive lock as the normal collector. This historical,
source-specific batch does not replace the regularly polled Juyuan series.
"""
import fcntl
import json
from . import collect as api
from .public_releases import METRIC, parse_oilchem_major

URLS = [
    'https://nenghua.mysteel.com/a/26100816/ED1DAA125D0752F8.html',
    'https://nenghua.mysteel.com/a/26111913/2FDAE5F7346FE9B4.html',
]


def main():
    root = api.ROOT
    with (root/'_state/collector.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state_path = root/'_state/state.json'
        state = json.loads(state_path.read_text())
        raws = [api.http(url) for url in URLS]
        rows = sorted([parse_oilchem_major(raw['body'].decode()) for raw in raws], key=lambda r:r['period_end'])
        job = dict(id='oilchem_original_2026_gap_audit', family='SC', source_label='Oilchem_Mysteel_public',
            folder='主营炼厂_Oilchem63家原始发布_独立候选')
        entry = api.artifact(job, METRIC, job['folder'], rows[0]['period_end']+'_to_'+rows[-1]['period_end'],
            dict(records=rows, provider='Oilchem / Mysteel', unit='percent', source_sample=63,
                 same_series_as_juyuan_verified=False, original_first_release_version_verified=False,
                 prior_week_values_inferred=False, scope='China major-refinery CDU utilization; public current-week facts only.'), raws)
        file, changed = api.store_capture(root, entry, state)
        state['jobs'][job['id']] = dict(job_id=job['id'], family='SC', status='ok', files=[file],
            last_attempt_at=api.now(), last_success_at=api.now(), new_captures=int(changed),
            source_scope='One-time original-release audit; not a replacement for the scheduled Juyuan series.')
        api.atomic_json(state_path, state)
        manifest = json.loads((root/'latest_manifest.json').read_text())
        manifest.update(updated_at=api.now(), jobs=state['jobs'], unique_capture_count=len(state['captures']))
        api.atomic_json(root/'latest_manifest.json', manifest)
        print(json.dumps(dict(records=len(rows), file=file, changed=changed)))


if __name__ == '__main__':
    main()
