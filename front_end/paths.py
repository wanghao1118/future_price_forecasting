"""Stable code and storage roots, independent of a module's physical folder."""
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = APP_ROOT.parent
DATA_LAKE = PROJECT_ROOT / 'data_lake'
LOCAL_NEWS_ROOT = DATA_LAKE / 'local_news'
NEWS_CATALOG_ROOT = LOCAL_NEWS_ROOT / 'catalog'
MACRO_FACTORS_ROOT = DATA_LAKE / 'macro_factors'
MACRO_NEWS_ROOT = DATA_LAKE / 'macro_news'
OIL_ROOT = MACRO_FACTORS_ROOT / 'oil'
RESULTS_ROOT = PROJECT_ROOT / 'results'
BMK_ROOT = PROJECT_ROOT / 'bmk' / 'data'
STRATEGY_ROOT = PROJECT_ROOT / 'strategy'


def news_catalog_path(name, app_root=None):
    """Use Local News metadata; honor explicit isolated collector roots."""
    if app_root is not None and Path(app_root).resolve() != APP_ROOT.resolve():
        return Path(app_root) / name
    return NEWS_CATALOG_ROOT / name


def storage_path(name, database=None):
    """Choose real workspace storage, or sibling storage for an isolated database."""
    if database is not None and Path(database).resolve() != (LOCAL_NEWS_ROOT / 'news.sqlite3').resolve():
        return Path(database).parent / name
    if name == 'benchmark':
        return BMK_ROOT
    if name in {'indicators', 'market', 'continuous-market'}:
        return MACRO_FACTORS_ROOT / name
    if name in {'news.sqlite3', 'ingestion', 'history-2026', 'translations', 'authority',
                'origin-review', 'origin-enrichment', 'source-checks', 'source-health',
                'source-maintenance-changes', 'source-onboarding', 'source-probe',
                'source-repair', 'utc-admission', 'timezone-verification'}:
        return LOCAL_NEWS_ROOT / name
    return RESULTS_ROOT / name


def ensure_workspace_layout():
    """Create real storage directories. Never create aliases or symbolic links."""
    for directory in (LOCAL_NEWS_ROOT, MACRO_FACTORS_ROOT, MACRO_NEWS_ROOT, RESULTS_ROOT,
                      BMK_ROOT, OIL_ROOT, RESULTS_ROOT / 'service'):
        directory.mkdir(parents=True, exist_ok=True)
