"""English identities and explicit retrieval functions for every supported factor."""
import json
import re
from pathlib import Path
from front_end.macro_data import SPECS
from .financial import HANDLERS as FINANCIAL, NAMES
from .petroleum import HANDLERS as PETROLEUM
from .contracts import HANDLERS as CONTRACTS

PETROLEUM_SPECS=json.loads((Path(__file__).parent/'catalog.json').read_text())
HANDLERS={**FINANCIAL,**PETROLEUM,**CONTRACTS}


def catalog():
    financial=[dict(spec,name=NAMES[identifier],source_name=spec['name'],domain='financial',
                    handler=FINANCIAL[identifier].__module__+'.'+FINANCIAL[identifier].__name__,
                    aliases=[identifier,spec.get('code',''),spec.get('factor',''),*({'dxy':['G1'],'us10y_real':['G2'],'us10y':['G2']}.get(identifier,[]))]) for identifier,spec in SPECS.items()]
    return financial+list(PETROLEUM_SPECS.values())


def resolve(name):
    if not isinstance(name,str) or not 1<=len(name.strip())<=240 or not name.isascii() or not re.search('[A-Za-z]',name):
        raise ValueError('english_factor_name_required')
    clean=lambda s:re.sub(r'[\s_\-/():.]+','',s).casefold()
    target=clean(name);found=[]
    for row in catalog():
        if target in {clean(x) for x in [row['id'],row['name'],*row.get('aliases',[])] if x}:
            found.append(row)
    if len(found)!=1:raise ValueError('ambiguous_factor_name' if found else 'unknown_factor_name')
    return found[0]
