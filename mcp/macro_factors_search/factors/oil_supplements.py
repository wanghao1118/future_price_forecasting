"""One discoverable, independent retrieval function per routed supplement."""
from front_end.oil_gap_supplements import SPECS
from .schemas import petroleum_series


def search_oil_wti_monthly_market(bundle, start_date, end_date):
    return petroleum_series(bundle, 'oil_wti_monthly_market', start_date, end_date, schema='contract_market')

def search_oil_wti_selection_panel(bundle, start_date, end_date):
    return petroleum_series(bundle, 'oil_wti_selection_panel', start_date, end_date, schema='selection_panel')

def search_oil_middle_east_actual_loadings(bundle, start_date, end_date):
    return petroleum_series(bundle, 'oil_middle_east_actual_loadings', start_date, end_date, schema='actual_loadings')

def search_oil_global_onshore_commercial_stocks(bundle, start_date, end_date):
    return petroleum_series(bundle, 'oil_global_onshore_commercial_stocks', start_date, end_date, schema='commercial_inventory')

def search_oil_brent_monthly_market(bundle, start_date, end_date):
    return petroleum_series(bundle, 'oil_brent_monthly_market', start_date, end_date, schema='contract_market')

def search_oil_brent_selection_panel(bundle, start_date, end_date):
    return petroleum_series(bundle, 'oil_brent_selection_panel', start_date, end_date, schema='selection_panel')

def search_oil_sc_monthly_market(bundle, start_date, end_date):
    return petroleum_series(bundle, 'oil_sc_monthly_market', start_date, end_date, schema='contract_market')

HANDLERS = {key: globals()['search_' + key] for key in SPECS}
CATALOG = {key: dict(spec, handler=HANDLERS[key].__module__ + '.' + HANDLERS[key].__name__)
           for key, spec in SPECS.items()}
