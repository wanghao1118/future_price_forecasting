"""English identities and explicit retrieval functions for every supported factor."""
import json
import re
import threading
from pathlib import Path
from front_end.macro_data import SPECS
from .financial import HANDLERS as FINANCIAL, NAMES
from .petroleum import HANDLERS as PETROLEUM
from .contracts import HANDLERS as CONTRACTS
from .oil_supplements import HANDLERS as OIL_SUPPLEMENTS, CATALOG as OIL_CATALOG

from .individual import HANDLERS as INDIVIDUAL, CATALOG as INDIVIDUAL_CATALOG
from .individual import refresh as refresh_individual

PETROLEUM_SPECS=json.loads((Path(__file__).parent/'catalog.json').read_text())
PETROLEUM_SPECS.update(OIL_CATALOG)
HANDLERS={**FINANCIAL,**PETROLEUM,**CONTRACTS,**OIL_SUPPLEMENTS}
LEGACY_HANDLERS=dict(HANDLERS)
LOCK=threading.RLock()
INDIVIDUAL_ADDITIONS={key:value for key,value in INDIVIDUAL_CATALOG.items() if key not in HANDLERS}
HANDLERS.update({key:INDIVIDUAL[key] for key in INDIVIDUAL_ADDITIONS})


def catalog():
    individual_catalog,individual_handlers,_=refresh_individual()
    additions={key:value for key,value in individual_catalog.items() if key not in LEGACY_HANDLERS}
    with LOCK:
        for identifier in set(INDIVIDUAL_ADDITIONS)-set(additions):
            HANDLERS.pop(identifier,None)
        HANDLERS.update({key:individual_handlers[key] for key in additions})
        INDIVIDUAL_ADDITIONS.clear();INDIVIDUAL_ADDITIONS.update(additions)
    from front_end.oil_gap_supplements import read_manifest, read_extension
    supplements=read_manifest().get('datasets',{})
    for identifier,entry in read_extension().get('datasets',{}).items():
        supplements[identifier]=dict(supplements.get(identifier,{}),**entry)
    financial=[dict(spec,name=NAMES[identifier],source_name=spec['name'],domain='financial',
                    handler=FINANCIAL[identifier].__module__+'.'+FINANCIAL[identifier].__name__,
                    aliases=[identifier,spec.get('code',''),spec.get('factor',''),*({'dxy':['G1'],'us10y_real':['G2'],'us10y':['G2']}.get(identifier,[]))]) for identifier,spec in SPECS.items()]
    petroleum=[]
    for row in PETROLEUM_SPECS.values():
        if row['id'] in OIL_CATALOG:
            entry=supplements.get(row['id'],{})
            row=dict(row,coverage=entry.get('status','not_collected'),gap_detail=entry.get('gaps',[]),
                     source=entry.get('source',''))
        petroleum.append(row)
    result=[]
    for row in financial+petroleum+list(additions.values()):
        individual=individual_catalog.get(row['id'])
        if individual:
            previous_name=row['name']
            row=dict(row,**{k:v for k,v in individual.items() if k not in {'handler','aliases'}})
            row['aliases']=list(dict.fromkeys([*row.get('aliases',[]),previous_name]))
        result.append(row)
    return result


def resolve(name):
    if not isinstance(name,str) or not 1<=len(name.strip())<=240 or not name.isascii() or not re.search('[A-Za-z]',name):
        raise ValueError('english_factor_name_required')
    clean=lambda s:re.sub(r'[\s_\-/():.]+','',s).casefold()
    target=clean(name);rows=catalog()
    exact=[row for row in rows if clean(row['id'])==target]
    if len(exact)==1:return exact[0]
    found=[]
    for row in rows:
        if target in {clean(x) for x in [row['id'],row['name'],*row.get('aliases',[])] if x}:
            found.append(row)
    canonical=[row for row in found if row.get('canonical_factor')]
    if canonical:found=canonical
    if len(found)!=1:raise ValueError('ambiguous_factor_name' if found else 'unknown_factor_name')
    return found[0]
