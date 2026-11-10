"""Interior MCP entrypoint. stdio stays default; opt-in loopback HTTP for Tunnel."""
import argparse
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--transport", choices=("stdio", "http"), default="stdio")
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", type=int, default=18765)
args = parser.parse_args()
if args.transport == "http":
    if args.host != "127.0.0.1":
        parser.error("Remote HTTP mode must bind 127.0.0.1 only")
    os.environ.setdefault("INTERIOR_MCP_DATA_ROOT", str(ROOT / "output" / "mcp_remote"))

# This repository's 'mcp' folder shadows the installed official Python SDK.
sys.path[:] = [s for s in sys.path if pathlib.Path(s or ".").resolve() != ROOT]
try:
    from mcp.server.fastmcp import FastMCP
    from mcp.server.transport_security import TransportSecuritySettings
except ImportError as exc:
    print("Official MCP SDK missing. Install: C:\\Python314\\python.exe -m pip install 'mcp>=1.30,<2'", file=sys.stderr)
    raise SystemExit(2) from exc
sys.path.insert(0, str(ROOT))
from interior_mcp.server import build_server

if __name__ == "__main__":
    if args.transport == "stdio":
        build_server(FastMCP).run(transport="stdio")
    else:
        import uvicorn
        from interior_mcp.http_transport import AuthorizedHTTP, SignedArtifacts, load_token
        token = load_token()
        signer = SignedArtifacts(token)
        security = TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=["interior.world2.co", "127.0.0.1:" + str(args.port),
                           "localhost:" + str(args.port)],
            allowed_origins=["https://interior.world2.co"])
        mcp_server = build_server(FastMCP, remote=True, signer=signer, host=args.host,
                                  port=args.port, streamable_http_path="/mcp",
                                  stateless_http=True, json_response=True,
                                  max_sessions=16, max_request_body_size=1048576,
                                  transport_security=security)
        asgi = AuthorizedHTTP(mcp_server.streamable_http_app(), token, signer)
        uvicorn.run(asgi, host="127.0.0.1", port=args.port,
                    access_log=False, log_level="warning")
