"""Independent adapters refreshed from the frontend's canonical factor index."""
from copy import deepcopy
import re
import threading
from front_end.factor_store import plan,petroleum_rows
from front_end.indicator_archive import digest
from .financial import HANDLERS as FINANCIAL

DEFINITIONS=plan()
LOCK=threading.RLock()
_SIGNATURE=None


def make_handler(spec):
    if spec['domain']=='petroleum':
        def retrieve(bundle,start_date,end_date):
            return list(petroleum_rows(bundle,spec,start_date,end_date))
    else:
        def retrieve(payload):
            return [row for row in FINANCIAL[spec['source_indicator']](payload) if row['id']==spec['series_id']]
    retrieve.__name__='search_'+spec['id']
    retrieve.__doc__='Read only '+spec['english_name']+'; retain its original source and time evidence.'
    return retrieve

HANDLERS={identifier:make_handler(spec) for identifier,spec in DEFINITIONS.items()}
CATALOG={identifier:dict(spec,name=spec['english_name'],source_name=spec['name'],
    handler=HANDLERS[identifier].__module__+'.'+HANDLERS[identifier].__name__,aliases=[identifier],canonical_factor=True)
    for identifier,spec in DEFINITIONS.items()}


def load_index():
    from front_end.factor_store import ensure
    return ensure()


def refresh():
    """Read metadata only. Future archive factors need no process restart."""
    global _SIGNATURE
    index=load_index()
    definitions={}
    for item in index['items']:
        identifier=item['id']
        if not re.fullmatch(r'[a-z][a-z0-9_]*',identifier) or identifier in definitions:
            raise ValueError('invalid_or_duplicate_canonical_factor')
        if item.get('domain') not in {'petroleum','financial'}:
            raise ValueError('unsupported_canonical_factor_domain')
        if item['domain']=='financial' and item.get('source_indicator') not in FINANCIAL:
            raise ValueError('unsupported_canonical_financial_source')
        definitions[identifier]={k:deepcopy(v) for k,v in item.items() if k not in {'capture','sha256'}}
    signature=digest(definitions)
    with LOCK:
        if signature!=_SIGNATURE:
            handlers={identifier:make_handler(spec) for identifier,spec in definitions.items()}
            catalog={}
            for identifier,spec in definitions.items():
                english=str(spec.get('english_name') or identifier).translate(str.maketrans({'—':'-','–':'-','－':'-','’':"'",'‘':"'",'“':'"','”':'"'}))
                if not english.isascii():english=identifier
                catalog[identifier]=dict(spec,name=english,source_name=spec['name'],
                    handler=handlers[identifier].__module__+'.'+handlers[identifier].__name__,
                    aliases=[identifier],canonical_factor=True,
                    observation_value_field='value' if spec['domain']=='petroleum' else 'name' if spec.get('source_indicator')=='economic_calendar' else 'close',
                    observation_date_field='period_end' if spec['domain']=='petroleum' else 'scheduled_at' if spec.get('source_indicator')=='economic_calendar' else 'date')
            # Keep these objects stable for existing imports and callers.
            DEFINITIONS.clear();DEFINITIONS.update(definitions)
            HANDLERS.clear();HANDLERS.update(handlers)
            CATALOG.clear();CATALOG.update(catalog)
            _SIGNATURE=signature
        return deepcopy(CATALOG),dict(HANDLERS),index.get('updated_at')
