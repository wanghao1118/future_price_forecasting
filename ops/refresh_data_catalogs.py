"""Write compact requirement-tagged indexes; never rewrite source captures."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from front_end.data_requirements import factor_catalog, document_catalog
from front_end.macro_data import SPECS
from front_end.paths import MACRO_FACTORS_ROOT, MACRO_NEWS_ROOT


def main():
    factors=factor_catalog(list(SPECS.values()));documents=document_catalog()
    for path,value in [(MACRO_FACTORS_ROOT/'catalog.json',factors),(MACRO_NEWS_ROOT/'catalog.json',documents)]:
        temporary=path.with_suffix('.json.tmp');temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n');temporary.replace(path)
    print('Indexed',len(factors['indicators']),'oil series,',len(factors['financial_factors']),'financial factors,',len(documents['documents']),'documents/events')
    return factors,documents

if __name__=='__main__':main()
