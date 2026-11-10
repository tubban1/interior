"""Interior's stdio MCP entrypoint: python mcp/run_server.py."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
# The repository owns a directory called 'mcp', which shadows the SDK if root is
# on sys.path (or the working-directory empty entry is kept). Import SDK first.
sys.path[:] = [s for s in sys.path if pathlib.Path(s or ".").resolve() != ROOT]
try:
    from mcp.server.fastmcp import FastMCP  # Official Python MCP SDK
except ImportError as exc:
    print("Official MCP SDK missing. Install: C:\\Python314\\python.exe -m pip install mcp", file=sys.stderr)
    raise SystemExit(2) from exc
sys.path.insert(0, str(ROOT))
from interior_mcp.server import build_server

if __name__ == "__main__":
    build_server(FastMCP).run(transport="stdio")
