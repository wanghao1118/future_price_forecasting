"""Exact numerical tokens used to verify source citations."""
import re
NUMBER = re.compile(r"[+-]?\d+(?:,\d{3})*(?:\.\d+)?")

def numbers(text):
    return {m.group().replace(",", "").lstrip("+") for m in NUMBER.finditer(text)}
