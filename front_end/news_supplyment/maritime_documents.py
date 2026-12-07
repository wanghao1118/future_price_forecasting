"""Public official MSCIO document backup; no unsupported event inference."""
from datetime import datetime
from urllib.parse import urljoin, urlparse


def collect(job,api):
    output=[]
    for index_url in job['index_urls']:
        index=api.http(index_url,'html')
        parser=api.PublicArticleParser();parser.feed(index['body'].decode('utf-8'))
        urls=[]
        for link in parser.links:
            url=urljoin(index_url,link)
            parsed=urlparse(url)
            if parsed.hostname=='mscio.eu' and parsed.path.startswith('/media/documents/') and parsed.path.lower().endswith('.pdf'):
                urls.append(url)
        urls=list(dict.fromkeys(urls))[:job.get('documents_per_index',2)]
        if not urls:raise ValueError('official_maritime_index_no_pdf_documents')
        for url in urls:
            raw=api.http(url,'pdf')
            slug=urlparse(url).path.rsplit('/',1)[-1].rsplit('.',1)[0][:120]
            output.append(api.artifact(job,slug,job['folder'],datetime.now(api.TZ).date().isoformat(),
                dict(document_url=url,index_url=index_url,document_name=slug,language='en',
                     document_period_requires_content_review=True,manual_review_required=True,
                     publisher='MSCIO / EU NAVFOR official public document library',
                     index_success_does_not_imply_current_events_complete=True,
                     structured_disruption_or_restoration_event_extracted=False,
                     limitation='UKMTO mirror documents may be old. Weekly threat assessment is not a complete oil pipeline/port closure registry.'),
                [index,raw]))
    return output
