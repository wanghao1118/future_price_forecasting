"""Source-specific row layouts. Values are never inferred from another series."""
from front_end.indicator_archive import canonical, digest, timestamp


def daily_series(payload):
    return [dict(id='value', name=payload['indicator']['name'], unit=payload['indicator']['unit'], bars=payload.get('bars', []))]


def component_series(payload, components):
    views=payload.get('views', [])
    if not views:
        return daily_series(payload)
    return [dict(row, unit=row.get('unit',payload['indicator']['unit'])) for row in views if row['id'] in components]


def yuan_series(payload):
    return [dict(id='fx',name='Chinese Yuan Exchange Rate',unit='CNY/USD',bars=payload.get('series',{}).get('fx',[])),
            dict(id='premium',name='Shanghai London Gold Premium',unit='CNY/gram',bars=payload.get('series',{}).get('premium',[]))]


def calendar_series(payload):
    return [dict(id='schedule',name='US Economic Release Calendar',unit='event',bars=payload.get('events',[]))]


def petroleum_series(bundle, identifier, start_date, end_date, schema):
    rows=[]
    for original in bundle.get('rows',[]):
        if original['indicator_id']!=identifier or not start_date<=original['period_end']<=end_date:
            continue
        row=dict(original)
        dimensions=dict(row.get('dimensions',{}))
        # Exact contract, trade geography and source units travel with the value.
        # Schema labels explain each layout; no conversion or value substitution.
        row.update(date=row['period_end'],dimensions=dimensions,source_schema=schema)
        rows.append(row)
    return rows
