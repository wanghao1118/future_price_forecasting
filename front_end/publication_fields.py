"""Remove collection clocks from publication-based MCP records and audit inputs."""
import re

_FIELDS={
    'available_at','availability_basis','cache','cache_age_seconds','age_seconds',
    'body_cached_at','cached_at','fetched_at','retrieved_at','downloaded_at',
    'first_observed_at','first_seen_at','observed_at','schedule_observed_at',
    'collected_at','collection_time','ingested_at','ingestion_time',
    'source_capture','lineage_capture','metadata_as_of',
    'all_returned_fields_bound_to_same_capture','all_returned_source_fields_bound_to_same_capture',
    'source_value_bound_to_same_capture',
}


def collection_field(name):
    key=re.sub(r'(?<!^)(?=[A-Z])','_',str(name)).lower().replace('-','_')
    return key in _FIELDS or any(word in key for word in ('captured_at','capture_time','fetch_time','cached_time','retrieval_time','download_time','first_observed','first_seen'))


def publication_record(value):
    """Return a fresh recursive copy; source records and their hashes stay intact."""
    if isinstance(value,dict):return {key:publication_record(item) for key,item in value.items() if not collection_field(key)}
    if isinstance(value,list):return [publication_record(item) for item in value]
    if isinstance(value,tuple):return [publication_record(item) for item in value]
    return value
