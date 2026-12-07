"""Explicit per-factor retrieval functions for petroleum data."""
from .schemas import petroleum_series

HANDLERS = {}

def search_europe_commercial_crude_monthly(bundle, start_date, end_date):
    """Retrieve exact europe_commercial_crude_monthly; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'europe_commercial_crude_monthly', start_date, end_date, schema='utilization')

HANDLERS['europe_commercial_crude_monthly'] = search_europe_commercial_crude_monthly

def search_oil_in_transit(bundle, start_date, end_date):
    """Retrieve exact oil_in_transit; preserve stock fields and source boundaries."""
    return petroleum_series(bundle, 'oil_in_transit', start_date, end_date, schema='stock')

HANDLERS['oil_in_transit'] = search_oil_in_transit

def search_oil_floating(bundle, start_date, end_date):
    """Retrieve exact oil_floating; preserve stock fields and source boundaries."""
    return petroleum_series(bundle, 'oil_floating', start_date, end_date, schema='stock')

HANDLERS['oil_floating'] = search_oil_floating

def search_global_onshore_commercial_crude(bundle, start_date, end_date):
    """Retrieve exact global_onshore_commercial_crude; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'global_onshore_commercial_crude', start_date, end_date, schema='utilization')

HANDLERS['global_onshore_commercial_crude'] = search_global_onshore_commercial_crude

def search_japan_commercial_crude_monthly(bundle, start_date, end_date):
    """Retrieve exact japan_commercial_crude_monthly; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'japan_commercial_crude_monthly', start_date, end_date, schema='utilization')

HANDLERS['japan_commercial_crude_monthly'] = search_japan_commercial_crude_monthly

def search_middle_east_actual_crude_loadings(bundle, start_date, end_date):
    """Retrieve exact middle_east_actual_crude_loadings; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'middle_east_actual_crude_loadings', start_date, end_date, schema='trade_flow')

HANDLERS['middle_east_actual_crude_loadings'] = search_middle_east_actual_crude_loadings

def search_middle_east_crude_exports_monthly(bundle, start_date, end_date):
    """Retrieve exact middle_east_crude_exports_monthly; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'middle_east_crude_exports_monthly', start_date, end_date, schema='trade_flow')

HANDLERS['middle_east_crude_exports_monthly'] = search_middle_east_crude_exports_monthly

def search_middle_east_tanker_activity_proxy(bundle, start_date, end_date):
    """Retrieve exact middle_east_tanker_activity_proxy; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'middle_east_tanker_activity_proxy', start_date, end_date, schema='trade_flow')

HANDLERS['middle_east_tanker_activity_proxy'] = search_middle_east_tanker_activity_proxy

def search_country_crude_closing_stocks_monthly(bundle, start_date, end_date):
    """Retrieve exact country_crude_closing_stocks_monthly; preserve stock fields and source boundaries."""
    return petroleum_series(bundle, 'country_crude_closing_stocks_monthly', start_date, end_date, schema='stock')

HANDLERS['country_crude_closing_stocks_monthly'] = search_country_crude_closing_stocks_monthly

def search_asian_naphtha_imports_monthly_all_origins(bundle, start_date, end_date):
    """Retrieve exact asian_naphtha_imports_monthly_all_origins; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'asian_naphtha_imports_monthly_all_origins', start_date, end_date, schema='trade_flow')

HANDLERS['asian_naphtha_imports_monthly_all_origins'] = search_asian_naphtha_imports_monthly_all_origins

def search_china_major_refinery_cdu_oilchem63_candidate(bundle, start_date, end_date):
    """Retrieve exact china_major_refinery_cdu_oilchem63_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'china_major_refinery_cdu_oilchem63_candidate', start_date, end_date, schema='utilization')

HANDLERS['china_major_refinery_cdu_oilchem63_candidate'] = search_china_major_refinery_cdu_oilchem63_candidate

def search_sc_refinery_major(bundle, start_date, end_date):
    """Retrieve exact sc_refinery_major; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'sc_refinery_major', start_date, end_date, schema='utilization')

HANDLERS['sc_refinery_major'] = search_sc_refinery_major

def search_sc_port_stocks(bundle, start_date, end_date):
    """Retrieve exact sc_port_stocks; preserve stock fields and source boundaries."""
    return petroleum_series(bundle, 'sc_port_stocks', start_date, end_date, schema='stock')

HANDLERS['sc_port_stocks'] = search_sc_port_stocks

def search_sc_warehouse(bundle, start_date, end_date):
    """Retrieve exact sc_warehouse; preserve warehouse fields and source boundaries."""
    return petroleum_series(bundle, 'sc_warehouse', start_date, end_date, schema='warehouse')

HANDLERS['sc_warehouse'] = search_sc_warehouse

def search_japan_naphtha_import_bahrain(bundle, start_date, end_date):
    """Retrieve exact japan_naphtha_import_bahrain; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'japan_naphtha_import_bahrain', start_date, end_date, schema='trade_flow')

HANDLERS['japan_naphtha_import_bahrain'] = search_japan_naphtha_import_bahrain

def search_japan_naphtha_import_iraq(bundle, start_date, end_date):
    """Retrieve exact japan_naphtha_import_iraq; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'japan_naphtha_import_iraq', start_date, end_date, schema='trade_flow')

HANDLERS['japan_naphtha_import_iraq'] = search_japan_naphtha_import_iraq

def search_japan_naphtha_import_kuwait(bundle, start_date, end_date):
    """Retrieve exact japan_naphtha_import_kuwait; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'japan_naphtha_import_kuwait', start_date, end_date, schema='trade_flow')

HANDLERS['japan_naphtha_import_kuwait'] = search_japan_naphtha_import_kuwait

def search_japan_naphtha_import_oman(bundle, start_date, end_date):
    """Retrieve exact japan_naphtha_import_oman; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'japan_naphtha_import_oman', start_date, end_date, schema='trade_flow')

HANDLERS['japan_naphtha_import_oman'] = search_japan_naphtha_import_oman

def search_japan_naphtha_import_qatar(bundle, start_date, end_date):
    """Retrieve exact japan_naphtha_import_qatar; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'japan_naphtha_import_qatar', start_date, end_date, schema='trade_flow')

HANDLERS['japan_naphtha_import_qatar'] = search_japan_naphtha_import_qatar

def search_japan_naphtha_import_saudi(bundle, start_date, end_date):
    """Retrieve exact japan_naphtha_import_saudi; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'japan_naphtha_import_saudi', start_date, end_date, schema='trade_flow')

HANDLERS['japan_naphtha_import_saudi'] = search_japan_naphtha_import_saudi

def search_japan_naphtha_import_middle_east(bundle, start_date, end_date):
    """Retrieve exact japan_naphtha_import_middle_east; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'japan_naphtha_import_middle_east', start_date, end_date, schema='trade_flow')

HANDLERS['japan_naphtha_import_middle_east'] = search_japan_naphtha_import_middle_east

def search_japan_naphtha_import_uae(bundle, start_date, end_date):
    """Retrieve exact japan_naphtha_import_uae; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'japan_naphtha_import_uae', start_date, end_date, schema='trade_flow')

HANDLERS['japan_naphtha_import_uae'] = search_japan_naphtha_import_uae

def search_middle_east_asia_naphtha_loadings(bundle, start_date, end_date):
    """Retrieve exact middle_east_asia_naphtha_loadings; preserve trade_flow fields and source boundaries."""
    return petroleum_series(bundle, 'middle_east_asia_naphtha_loadings', start_date, end_date, schema='trade_flow')

HANDLERS['middle_east_asia_naphtha_loadings'] = search_middle_east_asia_naphtha_loadings

def search_naphtha_cracker(bundle, start_date, end_date):
    """Retrieve exact naphtha_cracker; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'naphtha_cracker', start_date, end_date, schema='utilization')

HANDLERS['naphtha_cracker'] = search_naphtha_cracker

def search_cushing_crude_stocks(bundle, start_date, end_date):
    """Retrieve exact cushing_crude_stocks; preserve stock fields and source boundaries."""
    return petroleum_series(bundle, 'cushing_crude_stocks', start_date, end_date, schema='stock')

HANDLERS['cushing_crude_stocks'] = search_cushing_crude_stocks

def search_commercial_crude_ex_spr(bundle, start_date, end_date):
    """Retrieve exact commercial_crude_ex_spr; preserve stock fields and source boundaries."""
    return petroleum_series(bundle, 'commercial_crude_ex_spr', start_date, end_date, schema='stock')

HANDLERS['commercial_crude_ex_spr'] = search_commercial_crude_ex_spr

def search_refinery_crude_inputs(bundle, start_date, end_date):
    """Retrieve exact refinery_crude_inputs; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'refinery_crude_inputs', start_date, end_date, schema='utilization')

HANDLERS['refinery_crude_inputs'] = search_refinery_crude_inputs

