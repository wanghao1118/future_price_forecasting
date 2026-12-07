"""Independent supplementary observations; never silently substitute for strict oil signals."""
import calendar
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
import io
import json
from urllib.error import HTTPError
from urllib.parse import urlencode

ARCGIS = 'https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/'
MIDDLE_EAST = ['AE', 'BH', 'IQ', 'IR', 'KW', 'OM', 'QA', 'SA']
ASIAN_IMPORTERS = ['CN', 'IN', 'JP', 'KR', 'SG', 'TW']
MISSING = {'', '-', '..', '...', 'NA', 'N/A'}


def arcgis_rows(api, layer, parameters):
    """Use a count and stable pagination; HTTP 200 may still contain ArcGIS errors."""
    base = ARCGIS + layer + '/FeatureServer/0/query?'
    count_raw = api.http(base + urlencode(dict(where=parameters['where'], returnCountOnly='true', f='json')), 'json')
    count_data = json.loads(count_raw['body'])
    if 'error' in count_data or not isinstance(count_data.get('count'), int):
        raise ValueError('portwatch_count_query_failed')
    count = count_data['count']
    if count < 1 or count > 10000:
        raise ValueError('portwatch_unexpected_result_count')
    rows, raws = [], [count_raw]
    while len(rows) < count:
        raw = api.http(base + urlencode(dict(parameters, resultOffset=len(rows), resultRecordCount=1000,
                       orderByFields='ObjectId ASC', returnGeometry='false', f='json')), 'json')
        data = json.loads(raw['body'])
        if 'error' in data or not isinstance(data.get('features'), list) or not data['features']:
            raise ValueError('portwatch_page_query_failed')
        rows.extend(item['attributes'] for item in data['features']); raws.append(raw)
    if len(rows) != count or len({row['ObjectId'] for row in rows}) != count:
        raise ValueError('portwatch_missing_or_duplicate_page_records')
    return rows, raws


def tanker_windows(rows, ports, end_day, numeric):
    """No cargo identification, ton-to-barrel conversion, or missing-day zero fill."""
    identifiers = {port['portid'] for port in ports}
    by_key = {}
    for row in rows:
        day = date.fromisoformat(row['date'])
        port_id = row['portid']
        if port_id not in identifiers or (port_id, day) in by_key:
            raise ValueError('portwatch_unexpected_or_duplicate_port_day')
        value, calls = numeric(row['export_tanker']), numeric(row['portcalls_tanker'])
        if value < 0 or calls < 0 or calls != calls.to_integral_value():
            raise ValueError('portwatch_invalid_tanker_observation')
        by_key[port_id, day] = (value, calls)
    result = []
    for back in [1, 0]:
        end = end_day - timedelta(days=7*back)
        start = end - timedelta(days=6)
        days = [start + timedelta(days=offset) for offset in range(7)]
        per_port = []
        for port in ports:
            present = [day for day in days if (port['portid'], day) in by_key]
            missing = [day.isoformat() for day in days if day not in present]
            observed = sum((by_key[port['portid'], day][0] for day in present), Decimal(0))
            calls = sum((by_key[port['portid'], day][1] for day in present), Decimal(0))
            per_port.append(dict(portid=port['portid'], portname=port['portname'], ISO3=port['ISO3'],
                observed_days=len(present), missing_days=missing, complete_seven_days=not missing,
                observed_tanker_export_tonnes=str(observed), tanker_port_calls=str(calls),
                seven_day_tanker_export_tonnes=str(observed) if not missing else None))
        complete = all(row['complete_seven_days'] for row in per_port)
        observed = sum((numeric(row['observed_tanker_export_tonnes']) for row in per_port), Decimal(0))
        result.append(dict(period_start=start.isoformat(), period_end=end.isoformat(),
            expected_port_days=len(ports)*7, observed_port_days=sum(row['observed_days'] for row in per_port),
            complete_fixed_port_coverage=complete, observed_tanker_export_tonnes=str(observed),
            complete_total_tonnes=str(observed) if complete else None, ports=per_port))
    return result


def collect_portwatch(job, api):
    registry = json.loads((api.CODE_ROOT/job['port_registry']).read_text())
    ports = registry['ports']
    ids = [port['portid'] for port in ports]
    if len(ids) != len(set(ids)) or any(not value.replace('port', '').replace('fso', '').isdigit() for value in ids):
        raise ValueError('invalid_frozen_port_registry')
    where = 'portid IN (' + ','.join("'"+value+"'" for value in ids) + ')'
    statistics = [dict(statisticType='max', onStatisticField='date', outStatisticFieldName='latest_date')]
    latest_raw = api.http(ARCGIS+'Daily_Ports_Data/FeatureServer/0/query?'+urlencode(dict(
        where=where, outStatistics=json.dumps(statistics), f='json', returnGeometry='false')), 'json')
    latest = json.loads(latest_raw['body'])
    if 'error' in latest:
        raise ValueError('portwatch_latest_date_query_failed')
    end = date.fromisoformat(latest['features'][0]['attributes']['latest_date'])
    if end >= datetime.now(api.TZ).date():
        raise ValueError('portwatch_incomplete_current_day')
    start = date.fromisoformat(job['start_date']) if job.get('start_date') else end - timedelta(days=20)
    rows,raws=[],[];first=start
    # Keep each count-checked query below the service safety limit.
    while first<=end:
        last=min(first+timedelta(days=59),end)
        condition = where + f" AND date >= DATE '{first.isoformat()}' AND date <= DATE '{last.isoformat()}'"
        chunk,sources = arcgis_rows(api, 'Daily_Ports_Data', dict(where=condition,
            outFields='ObjectId,portid,portname,ISO3,date,export_tanker,import_tanker,portcalls_tanker'))
        rows.extend(chunk);raws.extend(sources);first=last+timedelta(days=1)
    windows = tanker_windows(rows, ports, end, api.number)
    return [api.artifact(job, 'middle_east_tanker_activity_proxy', job['folder'], start.isoformat()+'_to_'+end.isoformat(),
        {'records': sorted(rows, key=lambda row: (row['date'], row['portid'])), 'windows': windows,
         'countries': registry['countries'], 'frozen_port_count': len(ports), 'unit': 'metric_tonnes',
         'coverage_basis': 'Fixed PortWatch port polygons in eight countries; includes Yanbu and Fujairah. Not exhaustive oil terminals.',
         'cargo_identified_as_crude': False, 'destination_identified_as_asia': False,
         'observation_kind': 'AIS_modelled_tanker_trade_activity', 'strategy_ready': False,
         'limitation': 'Tankers include other liquid/gas cargoes. Estimated payload changes are not verified crude loadings. No conversion to barrels or inference of naphtha routing.'},
        [latest_raw]+raws, source_definition_url='https://portwatch.imf.org/pages/data-and-methodology')]


def select_jodi(raw, *, product, flow, unit, countries, numeric):
    output, seen = [], set()
    for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
        if row['ENERGY_PRODUCT'] != product or row['FLOW_BREAKDOWN'] != flow or row['UNIT_MEASURE'] != unit:
            continue
        if countries is not None and row['REF_AREA'] not in countries:
            continue
        if row['OBS_VALUE'].strip() in MISSING:
            continue
        key = row['REF_AREA'], row['TIME_PERIOD']
        if key in seen:
            raise ValueError('jodi_duplicate_country_period')
        seen.add(key)
        value = numeric(row['OBS_VALUE'])
        if value < 0:
            raise ValueError('jodi_negative_level_or_trade')
        period = datetime.strptime(row['TIME_PERIOD'], '%Y-%m').date()
        end = period.replace(day=calendar.monthrange(period.year, period.month)[1])
        output.append(dict(country_iso2=row['REF_AREA'], period_end=end.isoformat(),
            value=str(value), unit=unit, assessment_code=row.get('ASSESSMENT_CODE'),
            frequency='monthly', product_code=product, flow_code=flow))
    return sorted(output, key=lambda row: (row['period_end'], row['country_iso2']))


def download_jodi(job, api):
    year = datetime.now(api.TZ).year
    category = job['category']
    for current in [year, year-1]:
        url = f'https://www.jodidata.org/_resources/files/downloads/oil-data/annual-csv/{category}/{category}year{current}.csv'
        try:
            raw = api.http(url, max_bytes=32*1024*1024)
        except HTTPError as error:
            if error.code == 404:
                continue
            raise
        if not raw['body'].lstrip(b'\xef\xbb\xbf').startswith(b'REF_AREA,TIME_PERIOD,ENERGY_PRODUCT,'):
            raise ValueError('jodi_not_expected_csv')
        return raw
    raise ValueError('jodi_recent_annual_file_unavailable')


def collect_jodi(job, api):
    raw = download_jodi(job, api)
    if job['category'] == 'primary':
        exports = select_jodi(raw['body'], product='CRUDEOIL', flow='TOTEXPSB', unit='KBD', countries=MIDDLE_EAST, numeric=api.number)
        stocks = select_jodi(raw['body'], product='CRUDEOIL', flow='CLOSTLV', unit='KBBL', countries=None, numeric=api.number)
        if not exports or not stocks:
            raise ValueError('jodi_primary_required_series_unavailable')
        latest = exports[-1]['period_end']
        covered = sorted({row['country_iso2'] for row in exports if row['period_end']==latest})
        return [api.artifact(job, 'middle_east_crude_exports_monthly', '中东各国原油月度出口_校验基准', latest,
            {'records': exports, 'fixed_countries': MIDDLE_EAST, 'countries_with_latest_values': covered,
             'missing_countries_latest': sorted(set(MIDDLE_EAST)-set(covered)), 'strategy_ready': False,
             'limitation': 'Monthly national customs/statistical exports, not weekly physical vessel loadings. Missing countries are not zero; no interpolation to weeks.'}, [raw]),
            api.artifact(job, 'country_crude_closing_stocks_monthly', '各国原油月末总库存_含政府口径', stocks[-1]['period_end'],
            {'records': stocks, 'strategic_reserves_excluded': False, 'global_commercial_total_computed': False,
             'strategy_ready': False, 'limitation': 'National primary stocks include government and stockholding organisations. Used for scope checks only; do not sum as global commercial onshore stocks.'}, [raw])]
    records = select_jodi(raw['body'], product='NAPHTHA', flow='TOTIMPSB', unit='KTONS', countries=ASIAN_IMPORTERS, numeric=api.number)
    if not records:
        raise ValueError('jodi_naphtha_imports_unavailable')
    latest = records[-1]['period_end']
    return [api.artifact(job, 'asian_naphtha_imports_monthly_all_origins', job['folder'], latest,
        {'records': records, 'selected_importers': ASIAN_IMPORTERS, 'origin_is_middle_east_verified': False,
         'strategy_ready': False, 'limitation': 'Monthly naphtha imports from all origins; not Middle-East-to-Asia weekly loadings. No backdating arrival quantities to departure weeks.'}, [raw])]


def collect(job, api):
    if job['multi_kind'] == 'portwatch':
        return collect_portwatch(job, api)
    if job['multi_kind'] == 'jodi':
        return collect_jodi(job, api)
    raise ValueError('unknown_multisource_job')
