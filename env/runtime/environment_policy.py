"""Host-owned tool permissions; model arguments cannot select an environment."""

ENV00_PROTOCOL = "env00-indicators-close-direction-return-range-v1-utc-30m"
ENV00_TOOL_MODE = "agent_initiated_indicators_only"
ENV00_EXTEND_PROTOCOL = "env00-extend-memory-closed-book-v1"
ENV00_EXTEND_TOOL_MODE = "closed_book_no_tools"
ENV02_PROTOCOL = "env02-no-tools-close-direction-return-range-v1"
ENV02_TOOL_MODE = "closed_book_no_tools"
ENV03_PROTOCOL = "env03-agent-search-close-direction-return-range-v1-utc-30m-s01"
ENV03_TOOL_MODE = "agent_initiated_local_search_with_s01"
ENV04_PROTOCOL = "env04-agent-search-close-direction-return-range-v1-utc-30m-s02"
ENV04_TOOL_MODE = "agent_initiated_local_search_with_s02"
NEWS_SEARCH_ENVIRONMENTS = ("env01", "env03", "env04")
SKILL_BY_ENVIRONMENT = {"env03": "s01", "env04": "s02"}


def memory_environment():
    from env.legacy.env00_extend.policy import memory_environment as implementation
    return implementation()


def environment_id(context):
    value = context.get("environment_id", "env01")
    if value not in ("env01", "env00", "env00-extend", "env02", "env03", "env04"):
        raise ValueError("未知评估环境")
    return value


def allowed_tools(context):
    base = _policy(context).allowed_tools(context)
    if environment_id(context) in NEWS_SEARCH_ENVIRONMENTS and context.get('market_data_manifest'):
        from env.runtime.experiment_market_data import tool_names
        base += tool_names(context)
    if environment_id(context) in NEWS_SEARCH_ENVIRONMENTS and context.get('contract_indicator_manifest'):
        from env.runtime.experiment_contract_indicators import tool_names
        base += tool_names(context)
    return base


def tool_mode(context):
    return _policy(context).tool_mode(context)


def skill_id(context):
    return _policy(context).skill_id(context)


def is_news_environment(value):
    environment = value if isinstance(value, str) else environment_id(value)
    return environment in NEWS_SEARCH_ENVIRONMENTS


def _policy(context):
    from importlib import import_module
    return import_module('env.legacy.' + environment_id(context).replace('-', '_') + '.policy')
