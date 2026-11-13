"""Real public MCP synthetic-only lifecycle QA. No real user data, print no design key.
Immediately delete created draft in finally; no GLB publication.
"""
import json, urllib.request, traceback, sys, pathlib, time
URL="https://interior.world2.co/mcp"
if len(sys.argv) != 2 or sys.argv[1] != "--live":
    raise SystemExit("Usage: python tools/production/probe_live_anonymous.py --live (creates and deletes synthetic data)")
def rpc(method,params,rid):
    payload=json.dumps({"jsonrpc":"2.0","id":rid,"method":method,"params":params}).encode()
    req=urllib.request.Request(URL,data=payload,method="POST",headers={
        "Content-Type":"application/json","Accept":"application/json, text/event-stream",
        "MCP-Protocol-Version":"2025-06-18"})
    with urllib.request.urlopen(req,timeout=12) as rsp:
        data=json.loads(rsp.read(1000000))
    if data.get("error"): raise RuntimeError(str(data["error"])[:160])
    return data["result"]
def tool(name,args,rid):
    response=rpc("tools/call",{"name":name,"arguments":args},rid)
    val=response.get("structuredContent")
    if val is None:
        val=json.loads(next(v["text"] for v in response.get("content",[]) if v.get("type")=="text"))
    if not isinstance(val,dict): raise RuntimeError("not_object_response")
    return val
def record(name,result):
    checks[name]=bool(result)
    print("PROBE",name, "PASS" if result else "FAIL",flush=True)
checks={}
design_id=None
design_key=None
rid=10
try:
    # No dimensions must not fabricate a room
    t=tool("create_design",{"request":"Synthetic room without any measured dimensions","goal":"new_design","allow_empty_room":False},rid);rid+=1
    record("missing_dimensions_no_creation",not t.get("design_id") and t.get("saved") is False and t.get("status") in ("needs_input","concept","error","blocked"))
    # Test explicit, safe, transient empty design, not a claim about furnishing
    c=tool("create_design",{
        "request":"Temporary synthetic Interior QA room with explicitly supplied dimensions, no furniture",
        "goal":"new_design",
        "room_width_cm":400,"room_depth_cm":350,"room_function":"living",
        "ceiling_height_cm":250,"allow_empty_room":True,
        "items":[]
    },rid);rid+=1
    if not(c.get("ok") is True and c.get("design_id") and c.get("design_key")):
        record("synthetic_create",False)
        print("CREATION_STATUS",str(c.get("status")),str((c.get("error") or {}).get("code")),str(c.get("reason")),flush=True)
    else:
        design_id,design_key=c["design_id"],c["design_key"]
        record("synthetic_create",True)
        scene=tool("get_scene",{"design_id":design_id,"design_key":design_key},rid);rid+=1
        record("authorized_scene",scene.get("ok") is True and scene.get("design_id")==design_id and isinstance(scene.get("room"),dict))
        wrong=tool("get_scene",{"design_id":design_id,"design_key":"not-the-private-key"},rid);rid+=1
        record("wrong_key_read_rejected",wrong.get("ok") is False)
        wrongdel=tool("delete_design",{"design_id":design_id,"design_key":"not-the-private-key"},rid);rid+=1
        record("wrong_key_delete_rejected",wrongdel.get("ok") is False)
finally:
    if design_id and design_key:
        try:
            d=tool("delete_design",{"design_id":design_id,"design_key":design_key},98)
            record("owner_delete",d.get("ok") is True and d.get("deleted") is True)
            if d.get("ok"):
                design_key=None
                gone=tool("get_scene",{"design_id":design_id,"design_key":"not-the-private-key"},99)
                record("deleted_design_unreadable",gone.get("ok") is False)
        except Exception as exc:
            record("owner_delete",False)
            print("CLEANUP_ERROR_TYPE",type(exc).__name__,flush=True)
print("RESULT",json.dumps(checks,sort_keys=True),flush=True)
sys.exit(0 if all(checks.values()) else 2)
