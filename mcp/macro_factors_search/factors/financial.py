"""Individual financial-factor extractors; component series retain their own dates and units."""
from .schemas import daily_series, component_series, yuan_series, calendar_series

NAMES = {'dxy': 'US Dollar Index', 'us10y_real': 'US 10 Year TIPS Real Yield', 'us10y': 'US 10 Year Treasury Yield', 'g8': 'Chinese Yuan Exchange Rate and Shanghai London Gold Premium', 'acm_tp10': 'US 10 Year ACM Term Premium', 'us30y': 'US 30 Year Treasury Yield', 'breakeven10y': 'US 10 Year Breakeven Inflation Rate', 'gpr': 'Geopolitical Risk Index', 'ofr_fsi': 'OFR Financial Stress Index', 'vix': 'CBOE VIX Volatility Index', 'spdr': 'SPDR Gold Holdings', 'cn_gold_reserves': 'China Central Bank Gold Reserves', 'us_epu': 'US Economic Policy Uncertainty Index', 'cn_house_yoy': 'China 70 City New Home Prices Year on Year', 'usd_reserve_share': 'US Dollar Share of Foreign Exchange Reserves', 'gold_reserve_share': 'Global Central Bank Gold Reserve Share', 'marshall_k': 'Marshall K Ratio', 'gold_physical_ratio': 'Global Physical Gold Demand to Mine Supply Ratio', 'sofr_iorb': 'SOFR IORB Liquidity Spread', 'gvz': 'CBOE Gold Volatility Index', 'cftc_gold_net': 'CFTC Gold Non Commercial Net Long Positions', 'comex_gold_stock': 'COMEX Gold Inventory', 'shfe_au_warrant': 'SHFE Gold Warehouse Warrants', 'comex_basis': 'COMEX Gold Futures Spot Basis', 'fed_cycle': 'Federal Reserve Policy Cycle', 'fed_total_assets': 'Federal Reserve Total Assets', 'gold_ratios': 'Gold Silver Oil Copper Ratios', 'economic_calendar': 'US Economic Release Calendar'}

HANDLERS = {}

def search_dxy(payload):
    """Read US Dollar Index from its source-specific structure."""
    return daily_series(payload)

HANDLERS['dxy'] = search_dxy

def search_us10y_real(payload):
    """Read US 10 Year TIPS Real Yield from its source-specific structure."""
    return daily_series(payload)

HANDLERS['us10y_real'] = search_us10y_real

def search_us10y(payload):
    """Read US 10 Year Treasury Yield from its source-specific structure."""
    return daily_series(payload)

HANDLERS['us10y'] = search_us10y

def search_g8(payload):
    """Read Chinese Yuan Exchange Rate and Shanghai London Gold Premium from its source-specific structure."""
    return yuan_series(payload)

HANDLERS['g8'] = search_g8

def search_acm_tp10(payload):
    """Read US 10 Year ACM Term Premium from its source-specific structure."""
    return daily_series(payload)

HANDLERS['acm_tp10'] = search_acm_tp10

def search_us30y(payload):
    """Read US 30 Year Treasury Yield from its source-specific structure."""
    return daily_series(payload)

HANDLERS['us30y'] = search_us30y

def search_breakeven10y(payload):
    """Read US 10 Year Breakeven Inflation Rate from its source-specific structure."""
    return daily_series(payload)

HANDLERS['breakeven10y'] = search_breakeven10y

def search_gpr(payload):
    """Read Geopolitical Risk Index from its source-specific structure."""
    return daily_series(payload)

HANDLERS['gpr'] = search_gpr

def search_ofr_fsi(payload):
    """Read OFR Financial Stress Index from its source-specific structure."""
    return daily_series(payload)

HANDLERS['ofr_fsi'] = search_ofr_fsi

def search_vix(payload):
    """Read CBOE VIX Volatility Index from its source-specific structure."""
    return daily_series(payload)

HANDLERS['vix'] = search_vix

def search_spdr(payload):
    """Read SPDR Gold Holdings from its source-specific structure."""
    return daily_series(payload)

HANDLERS['spdr'] = search_spdr

def search_cn_gold_reserves(payload):
    """Read China Central Bank Gold Reserves from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['cn_gold_reserves'] = search_cn_gold_reserves

def search_us_epu(payload):
    """Read US Economic Policy Uncertainty Index from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['us_epu'] = search_us_epu

def search_cn_house_yoy(payload):
    """Read China 70 City New Home Prices Year on Year from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['cn_house_yoy'] = search_cn_house_yoy

def search_usd_reserve_share(payload):
    """Read US Dollar Share of Foreign Exchange Reserves from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['usd_reserve_share'] = search_usd_reserve_share

def search_gold_reserve_share(payload):
    """Read Global Central Bank Gold Reserve Share from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['gold_reserve_share'] = search_gold_reserve_share

def search_marshall_k(payload):
    """Read Marshall K Ratio from its source-specific structure."""
    return component_series(payload, ['value', 'm2', 'gdp'])

HANDLERS['marshall_k'] = search_marshall_k

def search_gold_physical_ratio(payload):
    """Read Global Physical Gold Demand to Mine Supply Ratio from its source-specific structure."""
    return component_series(payload, ['value', 'central_banks', 'etf', 'bars_coins', 'mine'])

HANDLERS['gold_physical_ratio'] = search_gold_physical_ratio

def search_sofr_iorb(payload):
    """Read SOFR IORB Liquidity Spread from its source-specific structure."""
    return component_series(payload, ['value', 'sofr', 'iorb'])

HANDLERS['sofr_iorb'] = search_sofr_iorb

def search_gvz(payload):
    """Read CBOE Gold Volatility Index from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['gvz'] = search_gvz

def search_cftc_gold_net(payload):
    """Read CFTC Gold Non Commercial Net Long Positions from its source-specific structure."""
    return component_series(payload, ['value', 'long', 'short'])

HANDLERS['cftc_gold_net'] = search_cftc_gold_net

def search_comex_gold_stock(payload):
    """Read COMEX Gold Inventory from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['comex_gold_stock'] = search_comex_gold_stock

def search_shfe_au_warrant(payload):
    """Read SHFE Gold Warehouse Warrants from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['shfe_au_warrant'] = search_shfe_au_warrant

def search_comex_basis(payload):
    """Read COMEX Gold Futures Spot Basis from its source-specific structure."""
    return component_series(payload, ['value', 'futures', 'spot'])

HANDLERS['comex_basis'] = search_comex_basis

def search_fed_cycle(payload):
    """Read Federal Reserve Policy Cycle from its source-specific structure."""
    return component_series(payload, ['value', 'projections'])

HANDLERS['fed_cycle'] = search_fed_cycle

def search_fed_total_assets(payload):
    """Read Federal Reserve Total Assets from its source-specific structure."""
    return component_series(payload, ['value'])

HANDLERS['fed_total_assets'] = search_fed_total_assets

def search_gold_ratios(payload):
    """Read Gold Silver Oil Copper Ratios from its source-specific structure."""
    return component_series(payload, ['value', 'silver', 'oil', 'copper'])

HANDLERS['gold_ratios'] = search_gold_ratios

def search_economic_calendar(payload):
    """Read US Economic Release Calendar from its source-specific structure."""
    return calendar_series(payload)

HANDLERS['economic_calendar'] = search_economic_calendar

