"""Import the desktop's three requirement checklists without altering wording."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]

class Tables(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows=[]; self.row=None; self.cell=None
    def handle_starttag(self, tag, attrs):
        if tag=='tr': self.row=[]
        if tag in ('th','td') and self.row is not None: self.cell=[]
    def handle_data(self, value):
        if self.cell is not None: self.cell.append(value)
    def handle_endtag(self, tag):
        if tag in ('th','td') and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split())); self.cell=None
        if tag=='tr' and self.row is not None: self.rows.append(self.row); self.row=None


def main():
    target=ROOT/'data_lake/macro_factors/_metadata/requirements';target.mkdir(parents=True,exist_ok=True)
    records=[];sources=[]
    for family,total in [('WTI',8),('SC',9),('Brent',8)]:
        source=Path.home()/'Desktop/数据需求清单'/f'{family}策略v1.0_数据需求清单.html'
        raw=source.read_bytes();shutil.copy2(source,target/source.name)
        parser=Tables();parser.feed(raw.decode())
        rows=[r for r in parser.rows if len(r)==8 and r[0].isdigit()]
        if [int(r[0]) for r in rows]!=list(range(1,total+1)):raise ValueError('Requirement numbering changed: '+family)
        for r in rows:
            records.append(dict(tag=f'{family}-{r[0]}',family=family,number=int(r[0]),name=r[1],definition=r[2],frequency=r[3],
                source_status_at_checklist_date=r[4],workbench_status_at_checklist_date=r[5],priority=r[6],notes=r[7],
                source_file=source.name,source_sha256=hashlib.sha256(raw).hexdigest(),checklist_date='2026-12-03'))
        sources.append(dict(family=family,file=source.name,sha256=hashlib.sha256(raw).hexdigest()))
    (target/'catalog.json').write_text(json.dumps(dict(version=1,sources=sources,requirements=records),ensure_ascii=False,indent=2)+'\n')
    print(f'Imported {len(records)} numbered requirements')

if __name__=='__main__': main()
