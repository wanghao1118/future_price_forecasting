from mcp.local_search.service import main
from . import SERVICE_ID

if __name__ == "__main__":
    raise SystemExit(main(required_service=SERVICE_ID))
