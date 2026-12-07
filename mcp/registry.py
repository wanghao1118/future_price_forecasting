"""Fixed registry for independent Combined Search versions; imports stay lazy."""

from importlib import import_module

VERSIONS = {
    "neodata-local-search": ("mcp.combined_search_v1.service", "JointNewsSearch"),
    "neodata-local-search-v2": ("mcp.combined_search_v2.service", "JointNewsSearchV2"),
    "neodata-local-search-v3": ("mcp.combined_search_v3.service", "JointNewsSearchV3"),
    "neodata-local-search-v4": ("mcp.combined_search_v4.service", "JointNewsSearchV4"),
}
SERVICE_IDS = frozenset(VERSIONS)
QUESTION_SERVICE = "neodata-local-search-v4"


def module(service):
    return import_module(VERSIONS[service][0])


def search_class(service):
    return getattr(module(service), VERSIONS[service][1])


def verify_release(service, case, raw, gate, response, request=None):
    if service == QUESTION_SERVICE:
        return module(service).verify_release(case, raw, gate, response, request=request)
    return module(service).verify_release(case, raw, gate, response)


def call_news_tool(search, arguments):
    schema = search.tool["inputSchema"]
    if (not isinstance(arguments, dict) or set(arguments) - set(schema["properties"])
            or not set(schema["required"]).issubset(arguments)):
        return search.invalid_call(arguments)
    return search.search(**arguments)


def run_variant_search(service, recall, question, cutoff, keywords, limit=5, family="all", store=None, audit_dir=None):
    implementation = VERSIONS[service][0].rsplit(".", 1)[0] + ".orchestration"
    return import_module(implementation).run_variant_search(service, recall, question, cutoff, keywords, limit, family, store, audit_dir)


def original_public_articles(raw, returned):
    return import_module("mcp.combined_search_v1.orchestration").original_public_articles(raw, returned)
