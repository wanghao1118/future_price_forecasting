"""Original METI/e-Stat naphtha import observations, including explicit zeros."""
import base64
import calendar
from datetime import date
from decimal import Decimal
from html import unescape
import io
import json
from pathlib import Path
import re
import subprocess
import sys

SHEET='石油製品国・地域別輸入_5'
HEADERS={0:'時間軸コード',1:'データ年月',2:'地域コード',3:'地域名',4:'国コード',5:'国・地域名',8:'ナフサ量（kl）'}
COUNTRIES={'133':('iran','イラン'),'134':('iraq','イラク'),'135':('bahrain','バーレーン'),
 '137':('saudi','サウジアラビア'),'138':('kuwait','クウェート'),'140':('qatar','カタール'),
 '141':('oman','オマーン'),'147':('uae','アラブ首長国連邦')}
INDEX='https://www.e-stat.go.jp/stat-search/files?layout=dataset&query=naphtha'

def choose_edition(html):
    choices=[]
    for block in re.split(r'<article[^>]+class="stat-resource_list-item[^"\n]*"',html)[1:]:
        text=' '.join(unescape(re.sub('<[^>]*>',' ',block)).split())
        if not all(term in text for term in ['石油輸入調査','確報','製品月表']):continue
        period=re.search(r'調査年月\s+(\d{4})年(\d{1,2})月',text)
        published=re.search(r'公開（更新）日\s+(\d{4}-\d{2}-\d{2})',text)
        links=re.findall(r'href="(/stat-search/file-download\?statInfId=\d+&(?:amp;)?fileKind=0)"',block)
        if not period or not published or len(set(links))!=1:continue
        year,month=map(int,period.groups())
        if year!=2026:continue
        choices.append(dict(period=f'{year}-{month:02}',edition_date=published[1],url='https://www.e-stat.go.jp'+unescape(links[0])))
    if not choices:raise ValueError('meti_no_final_2026_edition')
    return max(choices,key=lambda c:(c['period'],c['edition_date']))

def extract_rows(rows):
    if len(rows)<5 or any(rows[3][col]!=label for col,label in HEADERS.items()):
        raise ValueError('meti_import_header_or_unit_changed')
    records={};omitted=[]
    for index,row in enumerate(rows[4:],5):
        if len(row)<9 or not re.fullmatch(r'2026\d{2}',str(row[1])):continue
        year,month=int(row[1][:4]),int(row[1][4:]);period=date(year,month,calendar.monthrange(year,month)[1]).isoformat()
        if str(row[2])!='03':continue
        code=str(row[4]) if row[4] is not None else None
        if code is None:
            if row[3]!='中東':raise ValueError('meti_region_identity_changed')
            name='middle_east'
        elif code in COUNTRIES:
            name,japanese=COUNTRIES[code]
            if row[5]!=japanese:raise ValueError('meti_country_identity_changed')
        else:continue
        value=row[8]
        # Suppressed, blank or absent countries never become numerical zero.
        if value is None or isinstance(value,str) or isinstance(value,bool):
            omitted.append(dict(country=name,period_end=period,source_marker=value));continue
        number=Decimal(str(value))
        if not number.is_finite() or number<0:raise ValueError('meti_invalid_quantity')
        key=(name,period)
        if key in records:raise ValueError('meti_duplicate_country_month')
        records[key]=dict(period_end=period,value=str(number),unit='kilolitres',
            source_sheet=SHEET,source_cell=f'I{index}',explicit_source_zero=number==0,
            record_origin=f'METI final survey / e-Stat, {SHEET}!I{index}')
    if not any(name=='middle_east' for name,_ in records):raise ValueError('meti_no_middle_east_observations')
    return dict(records=[dict(row,component=name) for (name,_),row in sorted(records.items())],omitted=omitted)

def parse_xlsx(body):
    import openpyxl
    workbook=openpyxl.load_workbook(io.BytesIO(body),read_only=True,data_only=True)
    if SHEET not in workbook.sheetnames:raise ValueError('meti_import_sheet_missing')
    return extract_rows(list(workbook[SHEET].iter_rows(values_only=True)))

def typed_reader(body):
    # Use the configured first-party bundled reader without changing project/global packages.
    executable=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3'
    if not executable.is_file():raise RuntimeError('bundled_spreadsheet_reader_unavailable')
    result=subprocess.run([str(executable),'-m','front_end.news_supplyment.meti_history','--extract'],
        input=base64.b64encode(body).decode(),capture_output=True,text=True,timeout=30,
        cwd=Path(__file__).resolve().parents[2])
    if result.returncode:raise ValueError('meti_typed_workbook_validation_failed')
    return json.loads(result.stdout)

def collect(job,api):
    index=api.http(INDEX);edition=choose_edition(index['body'].decode())
    source=api.http(edition['url']);parsed=typed_reader(source['body']);grouped={}
    for row in parsed['records']:
        row=dict(row);component=row.pop('component');row['source_publish_date']=edition['edition_date']
        grouped.setdefault(component,[]).append(row)
    output=[]
    for component,records in sorted(grouped.items()):
        output.append(api.artifact(job,'japan_naphtha_import_'+component,job['folder'],records[-1]['period_end'],
            dict(records=records,provider='METI / e-Stat',upstream='METI Petroleum Statistics final survey',
                unit='kilolitres',edition=edition,statistical_basis='Japan imports by loading country/region; not customs country of origin or weekly loadings.',
                source_omitted_countries_are_unknown=True,explicit_zeros_only=True,first_release_vintage_verified=False),
            [index,source]))
    return output

if __name__=='__main__':
    if sys.argv[1:]!=['--extract']:raise SystemExit('Use the collector handler or --extract')
    print(json.dumps(parse_xlsx(base64.b64decode(sys.stdin.read())),ensure_ascii=False))
