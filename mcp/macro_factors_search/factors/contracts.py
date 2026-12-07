"""Explicit per-factor retrieval functions for contracts data."""
from .schemas import petroleum_series

HANDLERS = {}

def search_BRN202603_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202603.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202603.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202603.ICE_official_settlements'] = search_BRN202603_ICE_official_settlements

def search_BRN202604_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202604.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202604.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202604.ICE_official_settlements'] = search_BRN202604_ICE_official_settlements

def search_BRN202605_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202605.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202605.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202605.ICE_official_settlements'] = search_BRN202605_ICE_official_settlements

def search_BRN202606_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202606.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202606.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202606.ICE_official_settlements'] = search_BRN202606_ICE_official_settlements

def search_BRN202607_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202607.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202607.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202607.ICE_official_settlements'] = search_BRN202607_ICE_official_settlements

def search_BRN202608_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202608.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202608.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202608.ICE_official_settlements'] = search_BRN202608_ICE_official_settlements

def search_BRN202609_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202609.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202609.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202609.ICE_official_settlements'] = search_BRN202609_ICE_official_settlements

def search_BRN202610_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202610.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202610.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202610.ICE_official_settlements'] = search_BRN202610_ICE_official_settlements

def search_BRN202611_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202611.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202611.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202611.ICE_official_settlements'] = search_BRN202611_ICE_official_settlements

def search_BRN202612_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202612.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202612.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202612.ICE_official_settlements'] = search_BRN202612_ICE_official_settlements

def search_BRN202701_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202701.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202701.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202701.ICE_official_settlements'] = search_BRN202701_ICE_official_settlements

def search_BRN202702_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202702.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202702.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202702.ICE_official_settlements'] = search_BRN202702_ICE_official_settlements

def search_BRN202702_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202702.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202702.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202702.ICE_historical_price_candidate'] = search_BRN202702_ICE_historical_price_candidate

def search_BRN202703_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202703.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202703.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202703.ICE_official_settlements'] = search_BRN202703_ICE_official_settlements

def search_BRN202703_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202703.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202703.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202703.ICE_historical_price_candidate'] = search_BRN202703_ICE_historical_price_candidate

def search_BRN202704_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202704.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202704.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202704.ICE_official_settlements'] = search_BRN202704_ICE_official_settlements

def search_BRN202704_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202704.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202704.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202704.ICE_historical_price_candidate'] = search_BRN202704_ICE_historical_price_candidate

def search_BRN202705_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202705.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202705.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202705.ICE_official_settlements'] = search_BRN202705_ICE_official_settlements

def search_BRN202705_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202705.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202705.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202705.ICE_historical_price_candidate'] = search_BRN202705_ICE_historical_price_candidate

def search_BRN202706_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202706.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202706.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202706.ICE_official_settlements'] = search_BRN202706_ICE_official_settlements

def search_BRN202706_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202706.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202706.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202706.ICE_historical_price_candidate'] = search_BRN202706_ICE_historical_price_candidate

def search_BRN202707_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202707.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202707.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202707.ICE_official_settlements'] = search_BRN202707_ICE_official_settlements

def search_BRN202707_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202707.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202707.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202707.ICE_historical_price_candidate'] = search_BRN202707_ICE_historical_price_candidate

def search_BRN202708_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202708.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202708.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202708.ICE_official_settlements'] = search_BRN202708_ICE_official_settlements

def search_BRN202708_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202708.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202708.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202708.ICE_historical_price_candidate'] = search_BRN202708_ICE_historical_price_candidate

def search_BRN202709_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202709.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202709.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202709.ICE_official_settlements'] = search_BRN202709_ICE_official_settlements

def search_BRN202709_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202709.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202709.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202709.ICE_historical_price_candidate'] = search_BRN202709_ICE_historical_price_candidate

def search_BRN202710_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202710.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202710.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202710.ICE_official_settlements'] = search_BRN202710_ICE_official_settlements

def search_BRN202710_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202710.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202710.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202710.ICE_historical_price_candidate'] = search_BRN202710_ICE_historical_price_candidate

def search_BRN202711_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202711.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202711.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202711.ICE_official_settlements'] = search_BRN202711_ICE_official_settlements

def search_BRN202711_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202711.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202711.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202711.ICE_historical_price_candidate'] = search_BRN202711_ICE_historical_price_candidate

def search_BRN202712_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202712.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202712.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202712.ICE_official_settlements'] = search_BRN202712_ICE_official_settlements

def search_BRN202712_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202712.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202712.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202712.ICE_historical_price_candidate'] = search_BRN202712_ICE_historical_price_candidate

def search_BRN202801_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202801.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202801.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202801.ICE_official_settlements'] = search_BRN202801_ICE_official_settlements

def search_BRN202801_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202801.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202801.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202801.ICE_historical_price_candidate'] = search_BRN202801_ICE_historical_price_candidate

def search_BRN202802_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202802.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202802.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202802.ICE_official_settlements'] = search_BRN202802_ICE_official_settlements

def search_BRN202802_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202802.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202802.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202802.ICE_historical_price_candidate'] = search_BRN202802_ICE_historical_price_candidate

def search_BRN202803_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202803.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202803.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202803.ICE_official_settlements'] = search_BRN202803_ICE_official_settlements

def search_BRN202803_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202803.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202803.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202803.ICE_historical_price_candidate'] = search_BRN202803_ICE_historical_price_candidate

def search_BRN202804_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202804.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202804.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202804.ICE_official_settlements'] = search_BRN202804_ICE_official_settlements

def search_BRN202804_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202804.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202804.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202804.ICE_historical_price_candidate'] = search_BRN202804_ICE_historical_price_candidate

def search_BRN202805_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202805.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202805.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202805.ICE_official_settlements'] = search_BRN202805_ICE_official_settlements

def search_BRN202805_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202805.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202805.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202805.ICE_historical_price_candidate'] = search_BRN202805_ICE_historical_price_candidate

def search_BRN202806_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202806.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202806.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202806.ICE_official_settlements'] = search_BRN202806_ICE_official_settlements

def search_BRN202806_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202806.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202806.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202806.ICE_historical_price_candidate'] = search_BRN202806_ICE_historical_price_candidate

def search_BRN202807_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202807.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202807.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202807.ICE_official_settlements'] = search_BRN202807_ICE_official_settlements

def search_BRN202807_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202807.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202807.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202807.ICE_historical_price_candidate'] = search_BRN202807_ICE_historical_price_candidate

def search_BRN202808_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202808.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202808.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202808.ICE_official_settlements'] = search_BRN202808_ICE_official_settlements

def search_BRN202808_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202808.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202808.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202808.ICE_historical_price_candidate'] = search_BRN202808_ICE_historical_price_candidate

def search_BRN202809_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202809.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202809.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202809.ICE_official_settlements'] = search_BRN202809_ICE_official_settlements

def search_BRN202809_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202809.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202809.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202809.ICE_historical_price_candidate'] = search_BRN202809_ICE_historical_price_candidate

def search_BRN202810_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202810.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202810.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202810.ICE_official_settlements'] = search_BRN202810_ICE_official_settlements

def search_BRN202810_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202810.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202810.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202810.ICE_historical_price_candidate'] = search_BRN202810_ICE_historical_price_candidate

def search_BRN202811_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202811.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202811.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202811.ICE_official_settlements'] = search_BRN202811_ICE_official_settlements

def search_BRN202811_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202811.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202811.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202811.ICE_historical_price_candidate'] = search_BRN202811_ICE_historical_price_candidate

def search_BRN202812_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202812.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202812.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202812.ICE_official_settlements'] = search_BRN202812_ICE_official_settlements

def search_BRN202812_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202812.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202812.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202812.ICE_historical_price_candidate'] = search_BRN202812_ICE_historical_price_candidate

def search_BRN202901_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202901.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202901.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202901.ICE_official_settlements'] = search_BRN202901_ICE_official_settlements

def search_BRN202901_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202901.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202901.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202901.ICE_historical_price_candidate'] = search_BRN202901_ICE_historical_price_candidate

def search_BRN202902_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202902.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202902.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202902.ICE_official_settlements'] = search_BRN202902_ICE_official_settlements

def search_BRN202902_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202902.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202902.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202902.ICE_historical_price_candidate'] = search_BRN202902_ICE_historical_price_candidate

def search_BRN202903_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202903.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202903.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202903.ICE_official_settlements'] = search_BRN202903_ICE_official_settlements

def search_BRN202903_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202903.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202903.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202903.ICE_historical_price_candidate'] = search_BRN202903_ICE_historical_price_candidate

def search_BRN202904_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202904.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202904.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202904.ICE_official_settlements'] = search_BRN202904_ICE_official_settlements

def search_BRN202905_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202905.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202905.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202905.ICE_official_settlements'] = search_BRN202905_ICE_official_settlements

def search_BRN202906_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202906.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202906.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202906.ICE_official_settlements'] = search_BRN202906_ICE_official_settlements

def search_BRN202906_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202906.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202906.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202906.ICE_historical_price_candidate'] = search_BRN202906_ICE_historical_price_candidate

def search_BRN202907_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202907.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202907.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202907.ICE_official_settlements'] = search_BRN202907_ICE_official_settlements

def search_BRN202908_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202908.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202908.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202908.ICE_official_settlements'] = search_BRN202908_ICE_official_settlements

def search_BRN202909_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202909.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202909.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202909.ICE_official_settlements'] = search_BRN202909_ICE_official_settlements

def search_BRN202910_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202910.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202910.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202910.ICE_official_settlements'] = search_BRN202910_ICE_official_settlements

def search_BRN202911_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202911.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202911.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202911.ICE_official_settlements'] = search_BRN202911_ICE_official_settlements

def search_BRN202912_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN202912.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202912.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN202912.ICE_official_settlements'] = search_BRN202912_ICE_official_settlements

def search_BRN202912_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202912.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202912.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN202912.ICE_historical_price_candidate'] = search_BRN202912_ICE_historical_price_candidate

def search_BRN203001_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203001.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203001.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203001.ICE_official_settlements'] = search_BRN203001_ICE_official_settlements

def search_BRN203002_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203002.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203002.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203002.ICE_official_settlements'] = search_BRN203002_ICE_official_settlements

def search_BRN203003_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203003.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203003.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203003.ICE_official_settlements'] = search_BRN203003_ICE_official_settlements

def search_BRN203004_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203004.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203004.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203004.ICE_official_settlements'] = search_BRN203004_ICE_official_settlements

def search_BRN203005_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203005.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203005.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203005.ICE_official_settlements'] = search_BRN203005_ICE_official_settlements

def search_BRN203006_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203006.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203006.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203006.ICE_official_settlements'] = search_BRN203006_ICE_official_settlements

def search_BRN203006_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN203006.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203006.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN203006.ICE_historical_price_candidate'] = search_BRN203006_ICE_historical_price_candidate

def search_BRN203007_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203007.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203007.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203007.ICE_official_settlements'] = search_BRN203007_ICE_official_settlements

def search_BRN203008_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203008.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203008.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203008.ICE_official_settlements'] = search_BRN203008_ICE_official_settlements

def search_BRN203009_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203009.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203009.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203009.ICE_official_settlements'] = search_BRN203009_ICE_official_settlements

def search_BRN203010_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203010.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203010.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203010.ICE_official_settlements'] = search_BRN203010_ICE_official_settlements

def search_BRN203011_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203011.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203011.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203011.ICE_official_settlements'] = search_BRN203011_ICE_official_settlements

def search_BRN203012_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203012.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203012.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203012.ICE_official_settlements'] = search_BRN203012_ICE_official_settlements

def search_BRN203012_ICE_historical_price_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN203012.ICE_historical_price_candidate; preserve utilization fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203012.ICE_historical_price_candidate', start_date, end_date, schema='utilization')

HANDLERS['BRN203012.ICE_historical_price_candidate'] = search_BRN203012_ICE_historical_price_candidate

def search_BRN203101_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203101.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203101.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203101.ICE_official_settlements'] = search_BRN203101_ICE_official_settlements

def search_BRN203102_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203102.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203102.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203102.ICE_official_settlements'] = search_BRN203102_ICE_official_settlements

def search_BRN203103_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203103.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203103.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203103.ICE_official_settlements'] = search_BRN203103_ICE_official_settlements

def search_BRN203104_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203104.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203104.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203104.ICE_official_settlements'] = search_BRN203104_ICE_official_settlements

def search_BRN203105_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203105.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203105.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203105.ICE_official_settlements'] = search_BRN203105_ICE_official_settlements

def search_BRN203106_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203106.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203106.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203106.ICE_official_settlements'] = search_BRN203106_ICE_official_settlements

def search_BRN203107_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203107.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203107.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203107.ICE_official_settlements'] = search_BRN203107_ICE_official_settlements

def search_BRN203108_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203108.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203108.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203108.ICE_official_settlements'] = search_BRN203108_ICE_official_settlements

def search_BRN203109_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203109.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203109.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203109.ICE_official_settlements'] = search_BRN203109_ICE_official_settlements

def search_BRN203110_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203110.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203110.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203110.ICE_official_settlements'] = search_BRN203110_ICE_official_settlements

def search_BRN203111_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203111.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203111.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203111.ICE_official_settlements'] = search_BRN203111_ICE_official_settlements

def search_BRN203112_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203112.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203112.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203112.ICE_official_settlements'] = search_BRN203112_ICE_official_settlements

def search_BRN203201_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203201.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203201.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203201.ICE_official_settlements'] = search_BRN203201_ICE_official_settlements

def search_BRN203202_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203202.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203202.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203202.ICE_official_settlements'] = search_BRN203202_ICE_official_settlements

def search_BRN203203_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203203.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203203.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203203.ICE_official_settlements'] = search_BRN203203_ICE_official_settlements

def search_BRN203204_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203204.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203204.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203204.ICE_official_settlements'] = search_BRN203204_ICE_official_settlements

def search_BRN203205_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203205.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203205.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203205.ICE_official_settlements'] = search_BRN203205_ICE_official_settlements

def search_BRN203206_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203206.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203206.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203206.ICE_official_settlements'] = search_BRN203206_ICE_official_settlements

def search_BRN203207_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203207.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203207.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203207.ICE_official_settlements'] = search_BRN203207_ICE_official_settlements

def search_BRN203208_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203208.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203208.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203208.ICE_official_settlements'] = search_BRN203208_ICE_official_settlements

def search_BRN203209_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203209.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203209.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203209.ICE_official_settlements'] = search_BRN203209_ICE_official_settlements

def search_BRN203210_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203210.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203210.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203210.ICE_official_settlements'] = search_BRN203210_ICE_official_settlements

def search_BRN203211_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203211.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203211.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203211.ICE_official_settlements'] = search_BRN203211_ICE_official_settlements

def search_BRN203212_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203212.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203212.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203212.ICE_official_settlements'] = search_BRN203212_ICE_official_settlements

def search_BRN203301_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203301.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203301.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203301.ICE_official_settlements'] = search_BRN203301_ICE_official_settlements

def search_BRN203302_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203302.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203302.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203302.ICE_official_settlements'] = search_BRN203302_ICE_official_settlements

def search_BRN203303_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203303.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203303.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203303.ICE_official_settlements'] = search_BRN203303_ICE_official_settlements

def search_BRN203304_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203304.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203304.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203304.ICE_official_settlements'] = search_BRN203304_ICE_official_settlements

def search_BRN203305_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203305.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203305.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203305.ICE_official_settlements'] = search_BRN203305_ICE_official_settlements

def search_BRN203306_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203306.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203306.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203306.ICE_official_settlements'] = search_BRN203306_ICE_official_settlements

def search_BRN203307_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203307.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203307.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203307.ICE_official_settlements'] = search_BRN203307_ICE_official_settlements

def search_BRN203308_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203308.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203308.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203308.ICE_official_settlements'] = search_BRN203308_ICE_official_settlements

def search_BRN203309_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203309.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203309.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203309.ICE_official_settlements'] = search_BRN203309_ICE_official_settlements

def search_BRN203310_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203310.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203310.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203310.ICE_official_settlements'] = search_BRN203310_ICE_official_settlements

def search_BRN203311_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203311.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203311.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203311.ICE_official_settlements'] = search_BRN203311_ICE_official_settlements

def search_BRN203312_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203312.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203312.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203312.ICE_official_settlements'] = search_BRN203312_ICE_official_settlements

def search_BRN203401_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203401.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203401.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203401.ICE_official_settlements'] = search_BRN203401_ICE_official_settlements

def search_BRN203402_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203402.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203402.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203402.ICE_official_settlements'] = search_BRN203402_ICE_official_settlements

def search_BRN203403_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203403.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203403.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203403.ICE_official_settlements'] = search_BRN203403_ICE_official_settlements

def search_BRN203404_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203404.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203404.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203404.ICE_official_settlements'] = search_BRN203404_ICE_official_settlements

def search_BRN203405_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203405.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203405.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203405.ICE_official_settlements'] = search_BRN203405_ICE_official_settlements

def search_BRN203406_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203406.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203406.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203406.ICE_official_settlements'] = search_BRN203406_ICE_official_settlements

def search_BRN203407_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203407.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203407.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203407.ICE_official_settlements'] = search_BRN203407_ICE_official_settlements

def search_BRN203408_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203408.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203408.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203408.ICE_official_settlements'] = search_BRN203408_ICE_official_settlements

def search_BRN203409_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203409.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203409.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203409.ICE_official_settlements'] = search_BRN203409_ICE_official_settlements

def search_BRN203410_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203410.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203410.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203410.ICE_official_settlements'] = search_BRN203410_ICE_official_settlements

def search_BRN203411_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203411.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203411.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203411.ICE_official_settlements'] = search_BRN203411_ICE_official_settlements

def search_BRN203412_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203412.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203412.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203412.ICE_official_settlements'] = search_BRN203412_ICE_official_settlements

def search_BRN203501_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203501.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203501.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203501.ICE_official_settlements'] = search_BRN203501_ICE_official_settlements

def search_BRN203502_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203502.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203502.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203502.ICE_official_settlements'] = search_BRN203502_ICE_official_settlements

def search_BRN203503_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203503.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203503.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203503.ICE_official_settlements'] = search_BRN203503_ICE_official_settlements

def search_BRN203504_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203504.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203504.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203504.ICE_official_settlements'] = search_BRN203504_ICE_official_settlements

def search_BRN203505_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203505.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203505.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203505.ICE_official_settlements'] = search_BRN203505_ICE_official_settlements

def search_BRN203506_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203506.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203506.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203506.ICE_official_settlements'] = search_BRN203506_ICE_official_settlements

def search_BRN203507_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203507.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203507.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203507.ICE_official_settlements'] = search_BRN203507_ICE_official_settlements

def search_BRN203508_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203508.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203508.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203508.ICE_official_settlements'] = search_BRN203508_ICE_official_settlements

def search_BRN203509_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203509.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203509.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203509.ICE_official_settlements'] = search_BRN203509_ICE_official_settlements

def search_BRN203510_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203510.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203510.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203510.ICE_official_settlements'] = search_BRN203510_ICE_official_settlements

def search_BRN203511_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203511.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203511.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203511.ICE_official_settlements'] = search_BRN203511_ICE_official_settlements

def search_BRN203512_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203512.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203512.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203512.ICE_official_settlements'] = search_BRN203512_ICE_official_settlements

def search_BRN203601_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203601.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203601.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203601.ICE_official_settlements'] = search_BRN203601_ICE_official_settlements

def search_BRN203602_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203602.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203602.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203602.ICE_official_settlements'] = search_BRN203602_ICE_official_settlements

def search_BRN203603_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203603.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203603.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203603.ICE_official_settlements'] = search_BRN203603_ICE_official_settlements

def search_BRN203604_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203604.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203604.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203604.ICE_official_settlements'] = search_BRN203604_ICE_official_settlements

def search_BRN203605_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203605.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203605.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203605.ICE_official_settlements'] = search_BRN203605_ICE_official_settlements

def search_BRN203606_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203606.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203606.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203606.ICE_official_settlements'] = search_BRN203606_ICE_official_settlements

def search_BRN203607_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203607.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203607.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203607.ICE_official_settlements'] = search_BRN203607_ICE_official_settlements

def search_BRN203608_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203608.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203608.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203608.ICE_official_settlements'] = search_BRN203608_ICE_official_settlements

def search_BRN203609_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203609.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203609.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203609.ICE_official_settlements'] = search_BRN203609_ICE_official_settlements

def search_BRN203610_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203610.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203610.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203610.ICE_official_settlements'] = search_BRN203610_ICE_official_settlements

def search_BRN203611_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203611.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203611.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203611.ICE_official_settlements'] = search_BRN203611_ICE_official_settlements

def search_BRN203612_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203612.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203612.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203612.ICE_official_settlements'] = search_BRN203612_ICE_official_settlements

def search_BRN203701_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203701.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203701.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203701.ICE_official_settlements'] = search_BRN203701_ICE_official_settlements

def search_BRN203702_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203702.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203702.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203702.ICE_official_settlements'] = search_BRN203702_ICE_official_settlements

def search_BRN203703_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203703.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203703.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203703.ICE_official_settlements'] = search_BRN203703_ICE_official_settlements

def search_BRN203704_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203704.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203704.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203704.ICE_official_settlements'] = search_BRN203704_ICE_official_settlements

def search_BRN203705_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203705.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203705.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203705.ICE_official_settlements'] = search_BRN203705_ICE_official_settlements

def search_BRN203706_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203706.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203706.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203706.ICE_official_settlements'] = search_BRN203706_ICE_official_settlements

def search_BRN203707_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203707.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203707.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203707.ICE_official_settlements'] = search_BRN203707_ICE_official_settlements

def search_BRN203708_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203708.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203708.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203708.ICE_official_settlements'] = search_BRN203708_ICE_official_settlements

def search_BRN203709_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203709.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203709.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203709.ICE_official_settlements'] = search_BRN203709_ICE_official_settlements

def search_BRN203710_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203710.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203710.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203710.ICE_official_settlements'] = search_BRN203710_ICE_official_settlements

def search_BRN203711_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203711.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203711.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203711.ICE_official_settlements'] = search_BRN203711_ICE_official_settlements

def search_BRN203712_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203712.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203712.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203712.ICE_official_settlements'] = search_BRN203712_ICE_official_settlements

def search_BRN203801_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203801.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203801.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203801.ICE_official_settlements'] = search_BRN203801_ICE_official_settlements

def search_BRN203802_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203802.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203802.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203802.ICE_official_settlements'] = search_BRN203802_ICE_official_settlements

def search_BRN203803_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203803.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203803.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203803.ICE_official_settlements'] = search_BRN203803_ICE_official_settlements

def search_BRN203804_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203804.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203804.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203804.ICE_official_settlements'] = search_BRN203804_ICE_official_settlements

def search_BRN203805_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203805.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203805.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203805.ICE_official_settlements'] = search_BRN203805_ICE_official_settlements

def search_BRN203806_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203806.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203806.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203806.ICE_official_settlements'] = search_BRN203806_ICE_official_settlements

def search_BRN203807_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203807.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203807.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203807.ICE_official_settlements'] = search_BRN203807_ICE_official_settlements

def search_BRN203808_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203808.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203808.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203808.ICE_official_settlements'] = search_BRN203808_ICE_official_settlements

def search_BRN203809_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203809.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203809.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203809.ICE_official_settlements'] = search_BRN203809_ICE_official_settlements

def search_BRN203810_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203810.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203810.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203810.ICE_official_settlements'] = search_BRN203810_ICE_official_settlements

def search_BRN203811_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203811.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203811.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203811.ICE_official_settlements'] = search_BRN203811_ICE_official_settlements

def search_BRN203812_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203812.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203812.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203812.ICE_official_settlements'] = search_BRN203812_ICE_official_settlements

def search_BRN203901_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203901.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203901.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203901.ICE_official_settlements'] = search_BRN203901_ICE_official_settlements

def search_BRN203902_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203902.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203902.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203902.ICE_official_settlements'] = search_BRN203902_ICE_official_settlements

def search_BRN203903_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203903.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203903.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203903.ICE_official_settlements'] = search_BRN203903_ICE_official_settlements

def search_BRN203904_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203904.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203904.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203904.ICE_official_settlements'] = search_BRN203904_ICE_official_settlements

def search_BRN203905_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203905.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203905.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203905.ICE_official_settlements'] = search_BRN203905_ICE_official_settlements

def search_BRN203906_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203906.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203906.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203906.ICE_official_settlements'] = search_BRN203906_ICE_official_settlements

def search_BRN203907_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203907.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203907.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203907.ICE_official_settlements'] = search_BRN203907_ICE_official_settlements

def search_BRN203908_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203908.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203908.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203908.ICE_official_settlements'] = search_BRN203908_ICE_official_settlements

def search_BRN203909_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203909.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203909.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203909.ICE_official_settlements'] = search_BRN203909_ICE_official_settlements

def search_BRN203910_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203910.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203910.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203910.ICE_official_settlements'] = search_BRN203910_ICE_official_settlements

def search_BRN203911_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203911.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203911.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203911.ICE_official_settlements'] = search_BRN203911_ICE_official_settlements

def search_BRN203912_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN203912.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN203912.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN203912.ICE_official_settlements'] = search_BRN203912_ICE_official_settlements

def search_BRN204001_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN204001.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN204001.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN204001.ICE_official_settlements'] = search_BRN204001_ICE_official_settlements

def search_BRN204002_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN204002.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN204002.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN204002.ICE_official_settlements'] = search_BRN204002_ICE_official_settlements

def search_BRN204003_ICE_official_settlements(bundle, start_date, end_date):
    """Retrieve exact BRN204003.ICE_official_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'BRN204003.ICE_official_settlements', start_date, end_date, schema='settlement')

HANDLERS['BRN204003.ICE_official_settlements'] = search_BRN204003_ICE_official_settlements

def search_BRN202702_202703_official_settlement_spread(bundle, start_date, end_date):
    """Retrieve exact BRN202702_202703_official_settlement_spread; preserve calendar_spread fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202702_202703_official_settlement_spread', start_date, end_date, schema='calendar_spread')

HANDLERS['BRN202702_202703_official_settlement_spread'] = search_BRN202702_202703_official_settlement_spread

def search_BRN202702_202703_spread_candidate(bundle, start_date, end_date):
    """Retrieve exact BRN202702_202703_spread_candidate; preserve calendar_spread fields and source boundaries."""
    return petroleum_series(bundle, 'BRN202702_202703_spread_candidate', start_date, end_date, schema='calendar_spread')

HANDLERS['BRN202702_202703_spread_candidate'] = search_BRN202702_202703_spread_candidate

def search_SC2602_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2602.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2602.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2602.INE_settlements'] = search_SC2602_INE_settlements

def search_SC2603_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2603.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2603.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2603.INE_settlements'] = search_SC2603_INE_settlements

def search_SC2604_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2604.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2604.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2604.INE_settlements'] = search_SC2604_INE_settlements

def search_SC2605_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2605.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2605.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2605.INE_settlements'] = search_SC2605_INE_settlements

def search_SC2606_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2606.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2606.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2606.INE_settlements'] = search_SC2606_INE_settlements

def search_SC2607_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2607.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2607.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2607.INE_settlements'] = search_SC2607_INE_settlements

def search_SC2608_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2608.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2608.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2608.INE_settlements'] = search_SC2608_INE_settlements

def search_SC2609_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2609.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2609.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2609.INE_settlements'] = search_SC2609_INE_settlements

def search_SC2610_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2610.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2610.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2610.INE_settlements'] = search_SC2610_INE_settlements

def search_SC2611_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2611.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2611.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2611.INE_settlements'] = search_SC2611_INE_settlements

def search_SC2612_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2612.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2612.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2612.INE_settlements'] = search_SC2612_INE_settlements

def search_SC2701_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2701.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2701.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2701.INE_settlements'] = search_SC2701_INE_settlements

def search_SC2702_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2702.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2702.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2702.INE_settlements'] = search_SC2702_INE_settlements

def search_SC2703_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2703.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2703.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2703.INE_settlements'] = search_SC2703_INE_settlements

def search_SC2704_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2704.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2704.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2704.INE_settlements'] = search_SC2704_INE_settlements

def search_SC2705_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2705.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2705.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2705.INE_settlements'] = search_SC2705_INE_settlements

def search_SC2706_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2706.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2706.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2706.INE_settlements'] = search_SC2706_INE_settlements

def search_SC2707_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2707.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2707.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2707.INE_settlements'] = search_SC2707_INE_settlements

def search_SC2708_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2708.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2708.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2708.INE_settlements'] = search_SC2708_INE_settlements

def search_SC2709_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2709.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2709.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2709.INE_settlements'] = search_SC2709_INE_settlements

def search_SC2710_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2710.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2710.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2710.INE_settlements'] = search_SC2710_INE_settlements

def search_SC2711_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2711.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2711.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2711.INE_settlements'] = search_SC2711_INE_settlements

def search_SC2712_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2712.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2712.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2712.INE_settlements'] = search_SC2712_INE_settlements

def search_SC2803_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2803.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2803.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2803.INE_settlements'] = search_SC2803_INE_settlements

def search_SC2806_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2806.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2806.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2806.INE_settlements'] = search_SC2806_INE_settlements

def search_SC2809_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2809.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2809.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2809.INE_settlements'] = search_SC2809_INE_settlements

def search_SC2812_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2812.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2812.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2812.INE_settlements'] = search_SC2812_INE_settlements

def search_SC2903_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2903.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2903.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2903.INE_settlements'] = search_SC2903_INE_settlements

def search_SC2906_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2906.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2906.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2906.INE_settlements'] = search_SC2906_INE_settlements

def search_SC2909_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2909.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2909.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2909.INE_settlements'] = search_SC2909_INE_settlements

def search_SC2912_INE_settlements(bundle, start_date, end_date):
    """Retrieve exact SC2912.INE_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'SC2912.INE_settlements', start_date, end_date, schema='settlement')

HANDLERS['SC2912.INE_settlements'] = search_SC2912_INE_settlements

def search_CLF27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF27.NYMEX_settlements'] = search_CLF27_NYMEX_settlements

def search_CLF28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF28.NYMEX_settlements'] = search_CLF28_NYMEX_settlements

def search_CLF29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF29.NYMEX_settlements'] = search_CLF29_NYMEX_settlements

def search_CLF30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF30.NYMEX_settlements'] = search_CLF30_NYMEX_settlements

def search_CLF31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF31.NYMEX_settlements'] = search_CLF31_NYMEX_settlements

def search_CLF32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF32.NYMEX_settlements'] = search_CLF32_NYMEX_settlements

def search_CLF33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF33.NYMEX_settlements'] = search_CLF33_NYMEX_settlements

def search_CLF34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF34.NYMEX_settlements'] = search_CLF34_NYMEX_settlements

def search_CLF35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF35.NYMEX_settlements'] = search_CLF35_NYMEX_settlements

def search_CLF36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF36.NYMEX_settlements'] = search_CLF36_NYMEX_settlements

def search_CLF37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF37.NYMEX_settlements'] = search_CLF37_NYMEX_settlements

def search_CLF38_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLF38.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLF38.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLF38.NYMEX_settlements'] = search_CLF38_NYMEX_settlements

def search_CLG27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG27.NYMEX_settlements'] = search_CLG27_NYMEX_settlements

def search_CLG28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG28.NYMEX_settlements'] = search_CLG28_NYMEX_settlements

def search_CLG29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG29.NYMEX_settlements'] = search_CLG29_NYMEX_settlements

def search_CLG30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG30.NYMEX_settlements'] = search_CLG30_NYMEX_settlements

def search_CLG31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG31.NYMEX_settlements'] = search_CLG31_NYMEX_settlements

def search_CLG32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG32.NYMEX_settlements'] = search_CLG32_NYMEX_settlements

def search_CLG33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG33.NYMEX_settlements'] = search_CLG33_NYMEX_settlements

def search_CLG34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG34.NYMEX_settlements'] = search_CLG34_NYMEX_settlements

def search_CLG35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG35.NYMEX_settlements'] = search_CLG35_NYMEX_settlements

def search_CLG36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG36.NYMEX_settlements'] = search_CLG36_NYMEX_settlements

def search_CLG37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG37.NYMEX_settlements'] = search_CLG37_NYMEX_settlements

def search_CLG38_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLG38.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLG38.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLG38.NYMEX_settlements'] = search_CLG38_NYMEX_settlements

def search_CLH27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH27.NYMEX_settlements'] = search_CLH27_NYMEX_settlements

def search_CLH28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH28.NYMEX_settlements'] = search_CLH28_NYMEX_settlements

def search_CLH29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH29.NYMEX_settlements'] = search_CLH29_NYMEX_settlements

def search_CLH30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH30.NYMEX_settlements'] = search_CLH30_NYMEX_settlements

def search_CLH31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH31.NYMEX_settlements'] = search_CLH31_NYMEX_settlements

def search_CLH32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH32.NYMEX_settlements'] = search_CLH32_NYMEX_settlements

def search_CLH33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH33.NYMEX_settlements'] = search_CLH33_NYMEX_settlements

def search_CLH34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH34.NYMEX_settlements'] = search_CLH34_NYMEX_settlements

def search_CLH35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH35.NYMEX_settlements'] = search_CLH35_NYMEX_settlements

def search_CLH36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH36.NYMEX_settlements'] = search_CLH36_NYMEX_settlements

def search_CLH37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLH37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLH37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLH37.NYMEX_settlements'] = search_CLH37_NYMEX_settlements

def search_CLJ27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ27.NYMEX_settlements'] = search_CLJ27_NYMEX_settlements

def search_CLJ28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ28.NYMEX_settlements'] = search_CLJ28_NYMEX_settlements

def search_CLJ29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ29.NYMEX_settlements'] = search_CLJ29_NYMEX_settlements

def search_CLJ30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ30.NYMEX_settlements'] = search_CLJ30_NYMEX_settlements

def search_CLJ31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ31.NYMEX_settlements'] = search_CLJ31_NYMEX_settlements

def search_CLJ32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ32.NYMEX_settlements'] = search_CLJ32_NYMEX_settlements

def search_CLJ33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ33.NYMEX_settlements'] = search_CLJ33_NYMEX_settlements

def search_CLJ34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ34.NYMEX_settlements'] = search_CLJ34_NYMEX_settlements

def search_CLJ35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ35.NYMEX_settlements'] = search_CLJ35_NYMEX_settlements

def search_CLJ36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ36.NYMEX_settlements'] = search_CLJ36_NYMEX_settlements

def search_CLJ37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLJ37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLJ37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLJ37.NYMEX_settlements'] = search_CLJ37_NYMEX_settlements

def search_CLK27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK27.NYMEX_settlements'] = search_CLK27_NYMEX_settlements

def search_CLK28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK28.NYMEX_settlements'] = search_CLK28_NYMEX_settlements

def search_CLK29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK29.NYMEX_settlements'] = search_CLK29_NYMEX_settlements

def search_CLK30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK30.NYMEX_settlements'] = search_CLK30_NYMEX_settlements

def search_CLK31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK31.NYMEX_settlements'] = search_CLK31_NYMEX_settlements

def search_CLK32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK32.NYMEX_settlements'] = search_CLK32_NYMEX_settlements

def search_CLK33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK33.NYMEX_settlements'] = search_CLK33_NYMEX_settlements

def search_CLK34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK34.NYMEX_settlements'] = search_CLK34_NYMEX_settlements

def search_CLK35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK35.NYMEX_settlements'] = search_CLK35_NYMEX_settlements

def search_CLK36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK36.NYMEX_settlements'] = search_CLK36_NYMEX_settlements

def search_CLK37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLK37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLK37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLK37.NYMEX_settlements'] = search_CLK37_NYMEX_settlements

def search_CLM27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM27.NYMEX_settlements'] = search_CLM27_NYMEX_settlements

def search_CLM28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM28.NYMEX_settlements'] = search_CLM28_NYMEX_settlements

def search_CLM29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM29.NYMEX_settlements'] = search_CLM29_NYMEX_settlements

def search_CLM30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM30.NYMEX_settlements'] = search_CLM30_NYMEX_settlements

def search_CLM31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM31.NYMEX_settlements'] = search_CLM31_NYMEX_settlements

def search_CLM32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM32.NYMEX_settlements'] = search_CLM32_NYMEX_settlements

def search_CLM33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM33.NYMEX_settlements'] = search_CLM33_NYMEX_settlements

def search_CLM34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM34.NYMEX_settlements'] = search_CLM34_NYMEX_settlements

def search_CLM35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM35.NYMEX_settlements'] = search_CLM35_NYMEX_settlements

def search_CLM36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM36.NYMEX_settlements'] = search_CLM36_NYMEX_settlements

def search_CLM37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLM37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLM37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLM37.NYMEX_settlements'] = search_CLM37_NYMEX_settlements

def search_CLN27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN27.NYMEX_settlements'] = search_CLN27_NYMEX_settlements

def search_CLN28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN28.NYMEX_settlements'] = search_CLN28_NYMEX_settlements

def search_CLN29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN29.NYMEX_settlements'] = search_CLN29_NYMEX_settlements

def search_CLN30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN30.NYMEX_settlements'] = search_CLN30_NYMEX_settlements

def search_CLN31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN31.NYMEX_settlements'] = search_CLN31_NYMEX_settlements

def search_CLN32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN32.NYMEX_settlements'] = search_CLN32_NYMEX_settlements

def search_CLN33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN33.NYMEX_settlements'] = search_CLN33_NYMEX_settlements

def search_CLN34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN34.NYMEX_settlements'] = search_CLN34_NYMEX_settlements

def search_CLN35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN35.NYMEX_settlements'] = search_CLN35_NYMEX_settlements

def search_CLN36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN36.NYMEX_settlements'] = search_CLN36_NYMEX_settlements

def search_CLN37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLN37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLN37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLN37.NYMEX_settlements'] = search_CLN37_NYMEX_settlements

def search_CLQ27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ27.NYMEX_settlements'] = search_CLQ27_NYMEX_settlements

def search_CLQ28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ28.NYMEX_settlements'] = search_CLQ28_NYMEX_settlements

def search_CLQ29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ29.NYMEX_settlements'] = search_CLQ29_NYMEX_settlements

def search_CLQ30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ30.NYMEX_settlements'] = search_CLQ30_NYMEX_settlements

def search_CLQ31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ31.NYMEX_settlements'] = search_CLQ31_NYMEX_settlements

def search_CLQ32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ32.NYMEX_settlements'] = search_CLQ32_NYMEX_settlements

def search_CLQ33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ33.NYMEX_settlements'] = search_CLQ33_NYMEX_settlements

def search_CLQ34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ34.NYMEX_settlements'] = search_CLQ34_NYMEX_settlements

def search_CLQ35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ35.NYMEX_settlements'] = search_CLQ35_NYMEX_settlements

def search_CLQ36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ36.NYMEX_settlements'] = search_CLQ36_NYMEX_settlements

def search_CLQ37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLQ37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLQ37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLQ37.NYMEX_settlements'] = search_CLQ37_NYMEX_settlements

def search_CLU27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU27.NYMEX_settlements'] = search_CLU27_NYMEX_settlements

def search_CLU28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU28.NYMEX_settlements'] = search_CLU28_NYMEX_settlements

def search_CLU29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU29.NYMEX_settlements'] = search_CLU29_NYMEX_settlements

def search_CLU30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU30.NYMEX_settlements'] = search_CLU30_NYMEX_settlements

def search_CLU31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU31.NYMEX_settlements'] = search_CLU31_NYMEX_settlements

def search_CLU32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU32.NYMEX_settlements'] = search_CLU32_NYMEX_settlements

def search_CLU33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU33.NYMEX_settlements'] = search_CLU33_NYMEX_settlements

def search_CLU34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU34.NYMEX_settlements'] = search_CLU34_NYMEX_settlements

def search_CLU35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU35.NYMEX_settlements'] = search_CLU35_NYMEX_settlements

def search_CLU36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU36.NYMEX_settlements'] = search_CLU36_NYMEX_settlements

def search_CLU37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLU37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLU37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLU37.NYMEX_settlements'] = search_CLU37_NYMEX_settlements

def search_CLV27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV27.NYMEX_settlements'] = search_CLV27_NYMEX_settlements

def search_CLV28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV28.NYMEX_settlements'] = search_CLV28_NYMEX_settlements

def search_CLV29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV29.NYMEX_settlements'] = search_CLV29_NYMEX_settlements

def search_CLV30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV30.NYMEX_settlements'] = search_CLV30_NYMEX_settlements

def search_CLV31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV31.NYMEX_settlements'] = search_CLV31_NYMEX_settlements

def search_CLV32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV32.NYMEX_settlements'] = search_CLV32_NYMEX_settlements

def search_CLV33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV33.NYMEX_settlements'] = search_CLV33_NYMEX_settlements

def search_CLV34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV34.NYMEX_settlements'] = search_CLV34_NYMEX_settlements

def search_CLV35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV35.NYMEX_settlements'] = search_CLV35_NYMEX_settlements

def search_CLV36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV36.NYMEX_settlements'] = search_CLV36_NYMEX_settlements

def search_CLV37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLV37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLV37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLV37.NYMEX_settlements'] = search_CLV37_NYMEX_settlements

def search_CLX27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX27.NYMEX_settlements'] = search_CLX27_NYMEX_settlements

def search_CLX28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX28.NYMEX_settlements'] = search_CLX28_NYMEX_settlements

def search_CLX29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX29.NYMEX_settlements'] = search_CLX29_NYMEX_settlements

def search_CLX30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX30.NYMEX_settlements'] = search_CLX30_NYMEX_settlements

def search_CLX31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX31.NYMEX_settlements'] = search_CLX31_NYMEX_settlements

def search_CLX32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX32.NYMEX_settlements'] = search_CLX32_NYMEX_settlements

def search_CLX33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX33.NYMEX_settlements'] = search_CLX33_NYMEX_settlements

def search_CLX34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX34.NYMEX_settlements'] = search_CLX34_NYMEX_settlements

def search_CLX35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX35.NYMEX_settlements'] = search_CLX35_NYMEX_settlements

def search_CLX36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX36.NYMEX_settlements'] = search_CLX36_NYMEX_settlements

def search_CLX37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLX37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLX37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLX37.NYMEX_settlements'] = search_CLX37_NYMEX_settlements

def search_CLZ27_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ27.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ27.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ27.NYMEX_settlements'] = search_CLZ27_NYMEX_settlements

def search_CLZ28_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ28.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ28.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ28.NYMEX_settlements'] = search_CLZ28_NYMEX_settlements

def search_CLZ29_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ29.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ29.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ29.NYMEX_settlements'] = search_CLZ29_NYMEX_settlements

def search_CLZ30_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ30.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ30.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ30.NYMEX_settlements'] = search_CLZ30_NYMEX_settlements

def search_CLZ31_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ31.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ31.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ31.NYMEX_settlements'] = search_CLZ31_NYMEX_settlements

def search_CLZ32_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ32.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ32.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ32.NYMEX_settlements'] = search_CLZ32_NYMEX_settlements

def search_CLZ33_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ33.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ33.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ33.NYMEX_settlements'] = search_CLZ33_NYMEX_settlements

def search_CLZ34_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ34.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ34.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ34.NYMEX_settlements'] = search_CLZ34_NYMEX_settlements

def search_CLZ35_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ35.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ35.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ35.NYMEX_settlements'] = search_CLZ35_NYMEX_settlements

def search_CLZ36_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ36.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ36.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ36.NYMEX_settlements'] = search_CLZ36_NYMEX_settlements

def search_CLZ37_NYMEX_settlements(bundle, start_date, end_date):
    """Retrieve exact CLZ37.NYMEX_settlements; preserve settlement fields and source boundaries."""
    return petroleum_series(bundle, 'CLZ37.NYMEX_settlements', start_date, end_date, schema='settlement')

HANDLERS['CLZ37.NYMEX_settlements'] = search_CLZ37_NYMEX_settlements

