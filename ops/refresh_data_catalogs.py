"""Write compact requirement-tagged indexes; never rewrite source captures."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from front_end.data_requirements import document_catalog
from front_end.factor_store import catalog as factor_catalog
from front_end.paths import MACRO_METADATA_ROOT, MACRO_NEWS_ROOT


def main():
    factors=factor_catalog();documents=document_catalog()
    for path,value in [(MACRO_METADATA_ROOT/'catalog.json',factors),(MACRO_NEWS_ROOT/'catalog.json',documents)]:
        temporary=path.with_suffix('.json.tmp');temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n');temporary.replace(path)
    from ops.export_macro_factor_catalog import main as export_mcp_catalog
    mcp_catalog=export_mcp_catalog()
    if {r['id'] for r in mcp_catalog['factors']}!={r['id'] for r in factors['indicators']}:
        raise ValueError('frontend_and_mcp_factor_identity_mismatch')
    print('Indexed',len(factors['indicators']),'individual factors,',len(documents['documents']),'documents/events')
    return factors,documents

if __name__=='__main__':main()
