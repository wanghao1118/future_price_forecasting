"""Stable code and storage roots, independent of a module's physical folder."""
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = APP_ROOT.parent
DATA_LAKE = PROJECT_ROOT / 'data_lake'
LOCAL_NEWS_ROOT = DATA_LAKE / 'local_news'
NEWS_CATALOG_ROOT = LOCAL_NEWS_ROOT / 'catalog'
MACRO_FACTORS_ROOT = DATA_LAKE / 'macro_factors'
MACRO_METADATA_ROOT = MACRO_FACTORS_ROOT / '_metadata'
MACRO_SOURCES_ROOT = MACRO_METADATA_ROOT / 'source_archives'
MACRO_NEWS_ROOT = DATA_LAKE / 'macro_news'
OIL_ROOT = MACRO_SOURCES_ROOT / 'oil'
RESULTS_ROOT = PROJECT_ROOT / 'results'
OPS_RUNTIME_ROOT = PROJECT_ROOT / 'ops' / 'runtime'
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
        return MACRO_SOURCES_ROOT / name
    if name in {'news.sqlite3', 'ingestion', 'history-2026', 'translations', 'authority',
                'origin-review', 'origin-enrichment', 'source-checks', 'source-health',
                'source-maintenance-changes', 'source-onboarding', 'source-probe',
                'source-repair', 'utc-admission', 'timezone-verification'}:
        return LOCAL_NEWS_ROOT / name
    return OPS_RUNTIME_ROOT / name


def ensure_workspace_layout():
    """Create real storage directories. Never create aliases or symbolic links."""
    for directory in (LOCAL_NEWS_ROOT, MACRO_FACTORS_ROOT, MACRO_NEWS_ROOT, RESULTS_ROOT,
                      BMK_ROOT, OIL_ROOT, OPS_RUNTIME_ROOT / 'service'):
        directory.mkdir(parents=True, exist_ok=True)


def resolve_source_path(path):
    """Locate retained source evidence after reorganization, without file aliases."""
    path = Path(path)
    if path.exists() or not path.is_absolute() or '..' in path.parts:
        return path
    for name in ('indicators', 'oil', 'oil_supplements', 'market', 'continuous-market',
                 'macro-factors-search', 'indicator-search'):
        try:
            relative = path.relative_to(MACRO_FACTORS_ROOT / name)
        except ValueError:
            continue
        return MACRO_SOURCES_ROOT / name / relative
    try:
        relative = path.relative_to(MACRO_NEWS_ROOT)
    except ValueError:
        return path
    if len(relative.parts) >= 3 and relative.parts[0] in {'WTI', 'SC', 'Brent'} and relative.parts[1] == 'data':
        descriptive = MACRO_NEWS_ROOT / 'sources' / 'data' / news_source_name('/'.join(relative.parts[2:-1]),relative.name)
        if descriptive.is_file():
            return descriptive
        return MACRO_NEWS_ROOT / 'sources' / 'data' / relative.name
    return path


def news_source_name(topic, filename):
    """Retain the original source context in a flat filename, not subfolders."""
    topic = str(topic or '').replace('/', '__').replace('\\', '__')
    return topic + '__' + filename if topic else filename


def oil_source_path(root, relative):
    """Resolve old document pointers while keeping captured envelopes unchanged."""
    root = Path(root)
    path = resolve_source_path(root / relative)
    if path.is_file() or root.resolve() != OIL_ROOT.resolve():
        return path
    parts = Path(relative).parts
    if parts and parts[0] == '..' and 'macro_news' in parts:
        tail = parts[parts.index('macro_news') + 1:]
        if '..' not in tail:
            return resolve_source_path(MACRO_NEWS_ROOT.joinpath(*tail))
    try:
        tail = path.relative_to(root)
    except ValueError:
        return path
    if len(tail.parts) >= 3 and tail.parts[0] in {'WTI', 'SC', 'Brent'} and tail.parts[1] == 'data':
        news = MACRO_NEWS_ROOT / 'sources' / 'data' / news_source_name('/'.join(tail.parts[2:-1]),tail.name)
        if news.is_file():
            return news
        news = MACRO_NEWS_ROOT / 'sources' / 'data' / tail.name
        if news.is_file():
            return news
    return path
