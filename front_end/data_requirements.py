"""Requirement tags and grouped views over independently versioned source data.

Tags describe relevance to a checklist item, not certification that its exact
statistical definition, first release or requested date coverage is satisfied.
"""
from functools import lru_cache
import json
import re
from front_end.paths import MACRO_METADATA_ROOT


@lru_cache(maxsize=1)
def requirements():
    return json.loads((MACRO_METADATA_ROOT/'requirements/catalog.json').read_text())['requirements']


LINKS = {
 'oil_wti_monthly_market':(['WTI-4'],'task_supplement'),
 'oil_wti_selection_panel':(['WTI-4','WTI-7'],'task_supplement'),
 'oil_middle_east_actual_loadings':(['Brent-1'],'task_supplement'),
 'oil_global_onshore_commercial_stocks':(['Brent-2'],'task_supplement'),
 'oil_brent_monthly_market':(['Brent-3','Brent-4'],'task_supplement'),
 'oil_brent_selection_panel':(['Brent-3','Brent-7'],'task_supplement'),
 'oil_sc_monthly_market':(['SC-3','SC-7'],'task_supplement'),
 'oil_task_03':(['WTI-5'],'publication_evidence'),
 'oil_task_08':(['SC-1'],'publication_evidence'),
 'oil_task_09':(['SC-2'],'sample_methodology_evidence'),
 'oil_task_11':(['SC-7','SC-9'],'dated_rule_evidence'),
 'commercial_crude_ex_spr':(['WTI-1'],'exact'),
 'cushing_crude_stocks':(['WTI-2'],'exact'),
 'refinery_crude_inputs':(['WTI-3'],'exact'),
 'eia_release_schedule':(['WTI-5'],'schedule'),
 'eia_explanatory_notes':(['WTI-6'],'reference'),
 'cme_holiday_calendar':(['WTI-7'],'reference'),
 'eia_fact_news_evidence':(['WTI-8'],'evidence'),
 'sc_warehouse':(['SC-1'],'exact'),
 'sc_refinery_major':(['SC-2'],'exact'),
 'china_major_refinery_cdu_oilchem63_candidate':(['SC-2'],'separate_candidate'),
 'naphtha_cracker':(['SC-4'],'regional_candidate'),
 'middle_east_asia_naphtha_loadings':(['SC-5'],'exact'),
 'ine_announcements':(['SC-6','SC-7'],'reference'),
 'sc_port_stocks':(['SC-8'],'supporting'),
 'middle_east_actual_crude_loadings':(['Brent-1'],'exact'),
 'global_onshore_commercial_crude':(['Brent-2'],'exact'),
 'oil_in_transit':(['Brent-5'],'exact'),
 'oil_floating':(['Brent-5'],'exact'),
 'ice_holiday_calendar':(['Brent-7'],'reference'),
 'mscio_advisories':(['Brent-6'],'reference'),
 'middle_east_tanker_activity_proxy':(['Brent-1'],'proxy_only'),
 'middle_east_crude_exports_monthly':(['Brent-1'],'monthly_control_only'),
 'country_crude_closing_stocks_monthly':(['Brent-2'],'scope_mismatch'),
 'japan_commercial_crude_monthly':(['Brent-2'],'regional_monthly_control_only'),
 'europe_commercial_crude_monthly':(['Brent-2'],'regional_monthly_control_only'),
 'asian_naphtha_imports_monthly_all_origins':(['SC-5'],'monthly_control_only'),
}


def annotation(identifier, family='', source_capture=''):
    tags,relation=LINKS.get(identifier,([], 'unmapped'))
    if re.fullmatch(r'CL[A-Z]\d{2}\.NYMEX_settlements',identifier):tags,relation=['WTI-4'],'exact_contract'
    elif re.fullmatch(r'SC\d{4}\.INE_settlements',identifier):tags,relation=['SC-3'],'exact_contract'
    elif re.fullmatch(r'BRN\d{6}\.ICE_official_settlements',identifier):tags,relation=['Brent-3','Brent-4'],'exact_contract'
    elif re.fullmatch(r'BRN\d{6}_\d{6}_official_settlement_spread',identifier):tags,relation=['Brent-3'],'fixed_pair'
    elif identifier.startswith('BRN') and identifier.endswith('_spread_candidate'):tags,relation=['Brent-3'],'price_candidate_only'
    elif identifier.startswith('BRN') and 'candidate' in identifier:tags,relation=['Brent-3','Brent-4'],'price_candidate_only'
    elif identifier.startswith('japan_naphtha_import_'):tags,relation=['SC-5'],'monthly_control_only'
    elif '海事' in source_capture or 'UKMTO' in source_capture:tags,relation=['Brent-6'],'reference'
    elif '公开原油货流' in source_capture:tags,relation=['Brent-1','Brent-2','Brent-8'],'supporting_document'
    elif '公开石脑油' in source_capture:tags,relation=['SC-5'],'supporting_document'
    definitions={r['tag']:r for r in requirements()}
    return dict(requirement_tags=list(tags),requirement_relation=relation,
        requirement_links=[dict(tag=tag,name=definitions[tag]['name'],definition=definitions[tag]['definition'],priority=definitions[tag]['priority']) for tag in tags],
        requirement_note='Tags identify the checklist item. They do not certify coverage, source scope or historical availability.' if tags else 'Outside the three desktop oil checklists.')


def factor_catalog(financial=None):
    from front_end.macro_news import catalog
    original=catalog()
    # Event schedules and nonnumeric documents belong to Macro News. Keep them
    # in the legacy combined bundle for existing MCP/environment integrations.
    indicators=[dict(row,**annotation(row['id'],row['family'])) for row in original['indicators']
                if row['frequency']!='event' and (row['versioned_observation_count'] or row['coverage']=='missing')]
    grouped=[]
    for requirement in requirements():
        linked=[row for row in indicators if requirement['tag'] in row['requirement_tags']]
        grouped.append(dict(requirement,series_ids=[r['id'] for r in linked],series_count=len(linked),
            observed_series_count=sum(bool(r['versioned_observation_count']) for r in linked)))
    return dict(status='ok',version='requirements-layout-v1',updated_at=original['updated_at'],indicators=indicators,
        requirements=grouped,financial_factors=[dict(row,**annotation(row["id"])) for row in financial or []],time_fields=original['time_fields'],limitations=original['limitations'])


def document_catalog():
    from front_end.macro_news import load
    bundle=load(); grouped={}
    for document in bundle['documents']:
        row=dict(document,**annotation(document['indicator'],document['family'],document.get('source_capture','')))
        # Canonical URL + family identifies a document, not each repeated capture.
        key=(document['family'],document['url'])
        previous=grouped.get(key)
        if previous:
            row['requirement_tags']=sorted(set(previous['requirement_tags']+row['requirement_tags']))
            row['first_observed_at']=min(previous['first_observed_at'],row['first_observed_at'])
            row['current']=previous['current'] or row['current']
            if previous['captured_at']>row['captured_at']:
                previous['requirement_tags']=row['requirement_tags'];previous['first_observed_at']=row['first_observed_at'];previous['current']=row['current'];row=previous
        grouped[key]=row
    from front_end.macro_news_content import content_info, extra_documents
    documents=[r for r in grouped.values() if r['current']]
    documents.extend(dict(r,**annotation(r['indicator'],r['family'],r.get('source_capture') or '')) for r in extra_documents())
    # Reviewed body-library entries may share a canonical URL with a native
    # source envelope. Return one article while retaining both relevance tags.
    unique={}
    for row in documents:
        key=(row['family'],row['url']);previous=unique.get(key)
        if previous:
            row=dict(row,requirement_tags=sorted(set(previous.get('requirement_tags',[])+row.get('requirement_tags',[]))),
                     first_observed_at=min(filter(None,[previous.get('first_observed_at'),row.get('first_observed_at')]),default=None))
        unique[key]=row
    documents=list(unique.values())
    documents=[dict(r,**content_info(r)) for r in documents]
    return dict(status='ok',version='local-article-bodies-v2',updated_at=bundle['source_updated_at'],
        documents=sorted(documents,key=lambda r:(r.get('first_observed_at') or '',r['title']),reverse=True),
        requirements=requirements(),deduplication='family + canonical source URL; immutable captures retained')
