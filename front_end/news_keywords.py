"""Shared English-keyword contract for every news search MCP."""

import unicodedata


ENGLISH_KEYWORDS_INSTRUCTION = (
    "Use English search keywords only. Translate concepts into English and transliterate names "
    "before calling any news search tool, even when the question or source news is in another language. "
    "Examples: crude oil inventories, gold demand, OPEC, Federal Reserve interest rates."
)
KEYWORDS_SCHEMA = {"type": "string", "minLength": 1, "maxLength": 256,
                   "description": ENGLISH_KEYWORDS_INSTRUCTION}
KEYWORDS_ERROR = {
    "code": "keywords_must_be_english", "retryable": True,
    "message": "新闻搜索关键词必须使用英文，例如 crude oil inventories。 "
               "Translate or transliterate the keywords into English and retry.",
}


class EnglishKeywordsRequired(ValueError):
    pass


def require_english_keywords(value):
    """Reject non-Latin scripts; permit English names, accents, numbers and punctuation.

    Language choice itself is specified by the tool contract. Script validation
    catches Chinese/mixed-language calls without adding a model or network request.
    """
    if (not isinstance(value, str) or not value.strip() or len(value) > 256
            or not any("a" <= char.lower() <= "z" for char in value)
            or any(char.isalpha() and not unicodedata.name(char, "").startswith("LATIN ")
                   for char in value)):
        raise EnglishKeywordsRequired(KEYWORDS_ERROR["message"])
    return value
