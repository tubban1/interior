"""Sessionless MCP 2026-07-28 compatibility over the existing FastMCP v1 core.

Supports the methods Interior actually offers: discover, tools, resources,
prompts. Old 2025 handshake-era traffic continues to use unmodified FastMCP.
This layer never accepts arbitrary server-initiated requests or exposes code
execution. Upgrade to the official mcp v2 SDK when the locked production
runtime can be migrated and full conformance tested.
"""
from __future__ import annotations
import base64
import binascii
import json
from fastapi import Request
from fastapi.responses import JSONResponse
from mcp import types

VERSION="2026-07-28"
SERVER_INFO={"name":"interior","version":"1.0.0"}
META={"io.modelcontextprotocol/serverInfo":SERVER_INFO}
VERSIONS=[VERSION,"2025-11-25","2025-06-18","2025-03-26"]

def _decode_header(value:str|None)->str|None:
    if value is None:return None
    if value.startswith("=?base64?") and value.endswith("?="):
        payload=value[len("=?base64?"):-2]
        try:
            return base64.b64decode(payload,validate=True).decode("utf-8")
        except (ValueError,binascii.Error,UnicodeDecodeError):
            return None
    # Header values must be plain visible ASCII with no whitespace edge.
    if value!=value.strip() or any(ord(c)<32 or ord(c)>126 for c in value):
        return None
    return value


METHODS={
    "tools/list":types.ListToolsRequest,
    "tools/call":types.CallToolRequest,
    "resources/list":types.ListResourcesRequest,
    "resources/templates/list":types.ListResourceTemplatesRequest,
    "resources/read":types.ReadResourceRequest,
    "prompts/list":types.ListPromptsRequest,
    "prompts/get":types.GetPromptRequest,
}
def error(id_,code:int,message:str,status:int=400):
    return JSONResponse({"jsonrpc":"2.0","id":id_,
                         "error":{"code":code,"message":message[:180]}},
                        status_code=status,headers={"Cache-Control":"no-store"})

async def handle(request:Request,service)->JSONResponse:
    # MCP 2026 stateless transport: no initialize, session id or GET stream.
    if request.method!="POST":
        return error(None,-32600,"Modern MCP requires one POST per request",405)
    from urllib.parse import urlsplit
    from main import BASE_URL
    allowed={"https://interior.world2.co",BASE_URL,
             "http://localhost:8000","http://127.0.0.1:8000"}
    allowed_hosts={urlsplit(u).hostname for u in allowed}
    if request.url.hostname not in allowed_hosts:
        return error(None,-32600,"Host not allowed",421)
    origin=request.headers.get("origin")
    if origin and origin not in allowed:
        return error(None,-32600,"Origin not allowed",403)
    try:
        raw=await request.json()
    except Exception:
        return error(None,-32700,"Malformed JSON")
    if not isinstance(raw,dict) or raw.get("jsonrpc")!="2.0" or "id" not in raw:
        return error(None,-32600,"Invalid JSON-RPC request")
    id_=raw["id"]
    if type(id_) not in (str,int):
        return error(None,-32600,"Invalid request id")
    method=raw.get("method")
    params=raw.get("params") or {}
    if not isinstance(params,dict):
        return error(id_,-32602,"Invalid params")
    hints=params.get("_meta") or {}
    if not isinstance(hints,dict):
        return error(id_,-32602,"Client _meta must be an object")
    if request.headers.get("Mcp-Protocol-Version")!=hints.get(
            "io.modelcontextprotocol/protocolVersion"):
        return error(id_,-32020,"HeaderMismatch: protocol version header/body differ",400)
    if hints.get("io.modelcontextprotocol/protocolVersion")!=VERSION:
        return JSONResponse({"jsonrpc":"2.0","id":id_,
               "error":{"code":-32022,"message":"Unsupported protocol version",
                        "data":{"supported":VERSIONS,"requested":hints.get("io.modelcontextprotocol/protocolVersion")}}},
                        status_code=400)
    if not isinstance(hints.get("io.modelcontextprotocol/clientCapabilities"),dict):
        return error(id_,-32602,"Client capabilities metadata required")
    if request.headers.get("Mcp-Method")!=method:
        return error(id_,-32020,"HeaderMismatch: Mcp-Method")
    if method in ("tools/call","resources/read","prompts/get"):
        source=params.get("uri") if method=="resources/read" else params.get("name")
        if not isinstance(source,str) or _decode_header(
                request.headers.get("Mcp-Name"))!=source:
            return error(id_,-32020,"HeaderMismatch: Mcp-Name")
    elif request.headers.get("Mcp-Name"):
        return error(id_,-32020,"HeaderMismatch: unexpected Mcp-Name")
    if method=="server/discover":
        result={
            "resultType":"complete",
            "supportedVersions":VERSIONS,
            "capabilities":{"tools":{},"resources":{},"prompts":{}},
            "instructions":"Interior provides nine design tools and bounded read-only catalog resources. "
                           "Private project tools require OAuth in the unified registry; credentials never belong in URLs.",
            "ttlMs":3600000,"cacheScope":"public","_meta":META,
        }
        return JSONResponse({"jsonrpc":"2.0","id":id_,"result":result})
    cls=METHODS.get(method)
    if cls is None:
        return error(id_,-32601,"Unknown or unsupported modern MCP method",404)
    try:
        normalized=cls.model_validate(raw)
        handler=service._mcp_server.request_handlers.get(cls)
        if handler is None:
            return error(id_,-32601,"Unsupported MCP capability",404)
        response=await handler(normalized)
        content=getattr(response,"root",response)
        values=content.model_dump(mode="json",by_alias=True,exclude_none=True)
        # 2026 resultType is mandatory on EVERY ordinary response.
        values["resultType"]="complete"
        existing=values.get("_meta") or {}
        values["_meta"]={**existing,**META}
        cacheable=method in ("tools/list","resources/list","resources/templates/list","prompts/list")
        if cacheable:
            values["ttlMs"]=60000
            values["cacheScope"]="public"
        elif method=="resources/read":
            # MCP 2026-07-28 requires both fields on *every* resources/read
            # result (PerRequestReadResourceResult), not only listing calls.
            # Conservative policy also covers future private resources.
            values["ttlMs"]=0
            values["cacheScope"]="private"
        return JSONResponse({"jsonrpc":"2.0","id":id_,"result":values},
                            headers={"Cache-Control":"public,max-age=60" if cacheable else "no-store"})
    except Exception:
        # Do not leak SQL, Python stack traces or secrets from tool execution.
        return error(id_,-32603,"Interior MCP request failed",500)
