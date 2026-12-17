"""Attach durable factor publication labels to source-bound MCP observations."""
from front_end.factor_publications import PublicationTimes, PUBLIC_FIELDS
from front_end.indicator_archive import digest
from front_end.indicator_archive import timestamp
from front_end.publication_fields import publication_record
from zoneinfo import ZoneInfo


def factor_observation(row):
    result=publication_record(row)
    # An article's publication is a different event from the indicator release.
    # The adopted factor clock and its original timezone conversion are sufficient.
    for name in ('publisher_reported_at','source_published_at','source_publish_date'):
        result.pop(name,None)
    if result.get('published_at'):
        try:result['published_at']=timestamp(result['published_at']).astimezone(ZoneInfo('Asia/Shanghai')).isoformat()
        except (TypeError,ValueError):pass
    return result


def financial_publication(publications, spec, row, snapshot, payload, source_id, series_id, calendar=False):
    observation_date = row.get('date') or (row.get('scheduled_at') or '')[:10]
    binding = dict(date=observation_date, period_end=observation_date,
        value=row.get('name') if calendar else row.get('close'),
        dimensions={'event': row.get('id')} if calendar else {},
        source=payload.get('source', {}).get('name', ''), source_indicator=source_id, source_field=series_id,
        source_version_sha256=digest(snapshot['entry']))
    metadata = publications.metadata(spec['id'], binding)
    if not metadata:
        return row
    result = dict(row)
    if row.get('published_at'):
        result['source_published_at'] = row['published_at']
    result.update({k: metadata[k] for k in PUBLIC_FIELDS if k in metadata})
    return result


def petroleum_publication(publications, spec, row):
    """Legacy single-series handlers retain their shape but use canonical identity."""
    if row.get('publication_metadata_ref') or (not spec.get('canonical_factor') and row.get('published_at')):
        return row
    from front_end.factor_store import project_oil, oil_mapping, supports_binding
    source_id=row.get('source_indicator',row.get('indicator_id'))
    if spec.get('canonical_factor'):
        binding=next((b for b in spec.get('source_bindings',[]) if b['indicator_id']==source_id),None)
        if binding is None:
            return row
        normalized=(row if row.get('source_field') and row.get('source_indicator') and row.get('indicator_id')==spec['id']
            else project_oil(row,spec,binding))
        metadata=publications.metadata(spec['id'],normalized)
        return dict(row,**{k:metadata[k] for k in PUBLIC_FIELDS if k in metadata}) if metadata else row

    # Exact-contract and multi-field legacy endpoints share the source-bound
    # publication registry with the independent factors. Do not infer a clock
    # from the observation date, another contract, or a different source value.
    from .factors.individual import DEFINITIONS
    labels=[]
    for factor_id, field in oil_mapping(spec):
        definition=DEFINITIONS.get(factor_id)
        binding=dict(indicator_id=source_id,field=field)
        if row.get(field) is None or not supports_binding(row,binding):
            continue
        if not definition or binding not in definition.get('source_bindings',[]):
            return row
        normalized=project_oil(row,definition,binding)
        metadata=publications.metadata(factor_id,normalized)
        if metadata is None:
            return row
        labels.append((field,metadata))
    if not labels:
        return row
    # Releasing a legacy row exposes every populated field. Wait for the latest
    # field clock, and retain all bindings so the combined boundary is auditable.
    metadata=max(labels,key=lambda item:timestamp(item[1]['published_at']))[1]
    fields={k:metadata[k] for k in PUBLIC_FIELDS if k in metadata}
    if len(labels)>1:
        fields['publication_metadata_ref']=dict(metadata['publication_metadata_ref'],
            field_bindings={field:label['publication_metadata_ref'] for field,label in labels})
    return dict(row,**fields)


def evidence_fields(row):
    if not row.get('published_at'):
        return {}
    result=dict(published_at=row['published_at'],publication_timestamp_estimated=bool(row.get('published_at_estimated')))
    if row.get('publication_metadata_ref'):
        result.update(publication_metadata_ref=row['publication_metadata_ref'],publication_registry_hash_verified=True)
    return result


def result_fields(row):
    return {'published_at': row['published_at']} if row.get('published_at') else {}
