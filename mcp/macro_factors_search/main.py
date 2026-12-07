"""Absolute-path stdio launcher; works regardless of the MCP client's cwd."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from mcp.macro_factors_search.service import main

if __name__ == '__main__':
    from front_end.paths import ensure_workspace_layout
    ensure_workspace_layout()
    main()
