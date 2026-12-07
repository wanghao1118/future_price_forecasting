"""Absolute-path stdio entry point. Python 3.9+, no external dependencies."""
import argparse
from pathlib import Path
import sys

FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER.parent))
from market_data_runtime import serve
from service import FinDeskMCP

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='FinDesk field-discoverable MCP')
    parser.add_argument('--env-file', help='Optional private .env; environment variables take precedence')
    args = parser.parse_args()
    serve(FinDeskMCP(FOLDER, env_file=args.env_file))
