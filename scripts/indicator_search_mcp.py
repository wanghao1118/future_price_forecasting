"""Absolute-path stdio launcher; works regardless of the MCP client's cwd."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from newsdesk.indicator_search import main

if __name__ == '__main__':
    main()
