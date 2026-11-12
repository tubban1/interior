#!/usr/bin/env python3
"""Read-only smoke-check Interior public MCP tools and actual furnishing capability.

Sends only initialize, tools/list and get_capabilities to a fixed HTTPS host.
Never creates, edits or accesses user designs, secrets or external asset URLs.
"""
import argparse
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from urllib.error import URLError, HTTPError

ROOT=Path(__file__).resolve().parents[2]
URL="https://interior.world2.co/mcp"
EXPECTED=["get_capabilities","create_design","get_design","refine_design",
          "add_furniture","remove_furniture","undo_design","delete_design",
          "get_scene"]
READONLY={"get_capabilities","get_design","get_scene"}
DESTRUCTIVE={"refine_design","remove_furniture","undo_design","delete_design"}

def post(method,params,id):
    payload=json.dumps({"jsonrpc":"2.0","id":id,"method":method,"params":params}).encode()
    req=Request(URL,data=payload,method="POST",headers={
        "Content-Type":"application/json",
        "Accept":"application/json, text/event-stream",
        "MCP-Protocol-Version":"2025-06-18"})
    with urlopen(req,timeout=12) as result:
        if not result.headers.get("Content-Type","").startswith("application/json"):
            raise ValueError("MCP did not return JSON")
        obj=json.loads(result.read(750000))
        if "error" in obj:
            raise ValueError("MCP JSON RPC error: "+str(obj["error"])[:170])
        return obj["result"]

def probe():
    init=post("initialize",{
        "protocolVersion":"2025-06-18",
        "capabilities":{},
        "clientInfo":{"name":"interior-submission-readiness","version":"1.0"}},1)
    listing=post("tools/list",{},2)
    tools=listing["tools"]
    names=[tool["name"] for tool in tools]
    name_match=(names==EXPECTED)
    annotations=[]
    for tool in tools:
        label=tool["name"]
        a=tool.get("annotations") or {}
        annot={
            "name":label,
            "readOnlyHint":a.get("readOnlyHint"),
            "destructiveHint":a.get("destructiveHint"),
            "openWorldHint":a.get("openWorldHint"),
            "inputSchema_present":bool(tool.get("inputSchema")),
            "outputSchema_present":bool(tool.get("outputSchema")),
        }
        annot["safety_annotations_match"]=(
            annot["readOnlyHint"]==(label in READONLY) and
            annot["destructiveHint"]==(label in DESTRUCTIVE) and
            annot["openWorldHint"] is False)
        annotations.append(annot)
    call=post("tools/call",{"name":"get_capabilities","arguments":{}},3)
    capability=call.get("structuredContent")
    if capability is None:
        texts=[c.get("text") for c in call.get("content",[])
               if c.get("type")=="text"]
        if not texts:
            raise ValueError("get_capabilities lacks text result")
        capability=json.loads(texts[0])
    report={
        "schema_version":1,
        "endpoint":URL,
        "transport":"Streamable HTTP",
        "protocolVersion":init.get("protocolVersion"),
        "server_name":init.get("serverInfo",{}).get("name"),
        "tools_exact_match":name_match,
        "tool_count":len(tools),
        "tool_names":names,
        "tool_annotations":annotations,
        "annotations_all_match":all(t["safety_annotations_match"] for t in annotations),
        "get_capabilities_ok":bool(capability.get("ok") and not call.get("isError")),
        "furniture_ready":capability.get("catalog",{}).get("furniture_ready"),
        "photo_upload_available":capability.get("photo_upload_available"),
        "actual_chatgpt_connector_verified":False,
        "actual_openai_submission_verified":False,
        "scope":"Read-only protocol smoke test, not approval, OAuth, GLB, viewer, or ChatGPT E2E",
    }
    return report

def main(argv=None):
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path)
    arg=ap.parse_args(argv)
    try:
        data=probe()
        if arg.out:
            arg.out.parent.mkdir(parents=True,exist_ok=True)
            arg.out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n","utf8")
        print(json.dumps(data,ensure_ascii=False))
        return 0 if data["tools_exact_match"] and data["annotations_all_match"] and data["get_capabilities_ok"] else 2
    except (URLError,HTTPError,ValueError,KeyError,TimeoutError) as e:
        print(json.dumps({"ok":False,"error_type":type(e).__name__,
                          "error":str(e)[:180]}),file=sys.stderr)
        return 2
if __name__=="__main__":
    sys.exit(main())
