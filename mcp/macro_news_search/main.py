"""Standalone stdio entry point for Macro News Search."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from front_end.private_config import load_private_aihub_config
load_private_aihub_config()
from mcp.macro_news_search.service import serve
serve()
