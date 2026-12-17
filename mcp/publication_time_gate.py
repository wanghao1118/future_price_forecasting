"""Opt-in, replayable publication-clock checks requested for overnight runs."""
from urllib.parse import urlsplit
from front_end.indicator_archive import digest, timestamp, write_json

POLICY='publication-cutoff-v1'
PROTOCOL='news-publication-cutoff-code-v1'
MACRO_VERSION='macro-news-publication-cutoff-code-v1'


def release(question,cutoff,articles,work=None):
    cutoff=timestamp(cutoff.isoformat() if hasattr(cutoff,'isoformat') else cutoff)
    approved=[];checks=[]
    for row in articles:
        reason='published_by_cutoff'
        try:
            if timestamp(row.get('published_at'))>cutoff:raise ValueError('publication_after_cutoff')
            for field in ('source_modified_at','article_modified_at','modified_at'):
                if row.get(field) and timestamp(row[field])>cutoff:raise ValueError('source_revision_after_cutoff')
            if not isinstance(row.get('body'),str) or not row['body'].strip():raise ValueError('missing_article_body')
            url=urlsplit(row.get('source_url',''))
            if url.scheme not in ('http','https') or not url.hostname:raise ValueError('invalid_source_url')
        except (ValueError,TypeError,KeyError) as error:
            reason=str(error) if str(error) in {'publication_after_cutoff','source_revision_after_cutoff','missing_article_body','invalid_source_url'} else 'unverifiable_publication_time'
        accepted=reason=='published_by_cutoff';checks.append(dict(id=row['id'],accepted=accepted,reason=reason))
        if accepted:approved.append(row)
    report=dict(protocol=PROTOCOL,model='deterministic-code',executed=True,status='ok',
                content_policy='full_stored_body',cutoff_utc=cutoff.isoformat(),question_sha256=digest(question),
                articles_sha256=digest(articles),checks=checks,accepted_ids=[r['id'] for r in approved],
                accepted=len(approved),rejected=len(articles)-len(approved),network_used=False)
    if work is not None:write_json(work/'publication-gate.json',report)
    return approved,report


def macro_audit(request,candidates,directory):
    # Candidates have already passed hard_reason: body hash, query interval
    # and published_at <= cutoff. No event-clock interpretation is performed.
    receipt=dict(agent='macro-news-publication-code-gate',model='deterministic-code',version=MACRO_VERSION,
                 status='passed' if candidates else 'not_needed_no_candidates',
                 request_sha256=digest(dict(request=request,candidates=candidates,version=MACRO_VERSION)),
                 checked=len(candidates),decisions=[dict(row_id=r['row_id'],safe=True,reason='published_by_cutoff') for r in candidates],batches=[])
    write_json(directory/'agent-receipt.json',receipt)
    return receipt
