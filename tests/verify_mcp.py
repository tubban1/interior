"""Task20 real stdio MCP A5/A6/A7 regression, safe to run repeatedly.
Each execution creates three fresh run directories under output/task20/mcp_runs.
Nonzero exit on ANY failed step or inconsistent normalized JSON/GLB hash.
"""
import asyncio,copy,hashlib,json,os,pathlib,re,shutil,sys,time,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path[:]=[x for x in sys.path if pathlib.Path(x or ".").resolve()!=ROOT]
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

OUT=pathlib.Path(os.environ.get("INTERIOR_VERIFY_MCP_OUT", str(ROOT/"output"/"task20"))).resolve()
DATA=ROOT/"output"/"mcp"
BATCH="batch_"+uuid.uuid4().hex[:12]

def payload(call):
    r=call.structuredContent
    if isinstance(r,dict):
        return r.get("result",r) if "result" in r else r
    for v in call.content:
        if getattr(v,"type","")=="text":
            try:return json.loads(v.text)
            except ValueError:pass
    return {"ok":False,"error":{"code":"BAD_RESPONSE","message":str(call)[:400]}}

def normalize(obj,workdir):
    if isinstance(obj,dict):
        return {key:normalize(val,workdir) for key,val in sorted(obj.items())
                if key not in ("elapsed_s","log","timings","duration_s")}
    if isinstance(obj,list):return [normalize(x,workdir) for x in obj]
    if isinstance(obj,str):
        return obj.replace(str(workdir),"<RUN>").replace(str(ROOT),"<ROOT>").replace(str(DATA),"<DATA>")
    return obj

def checksum(path):
    h=hashlib.sha256()
    with open(path,"rb") as stream:
        for piece in iter(lambda:stream.read(1024*1024),b""):h.update(piece)
    return h.hexdigest()

async def once(number):
    working=OUT/"mcp_runs"/BATCH/f"run_{number:02d}"
    working.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(DATA/"catalog_index.json",working/"catalog_index.json")
    config=StdioServerParameters(command=sys.executable,
        args=["-B",str(ROOT/"mcp"/"run_server.py")],
        env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","INTERIOR_MCP_DATA_ROOT":str(working)})
    sequence=[]; timing={}; item_preview=None; eevee=None
    async with stdio_client(config) as (reader,writer):
        async with ClientSession(reader,writer) as session:
            await session.initialize()
            tool_names=sorted(t.name for t in (await session.list_tools()).tools)
            async def call(name,args,record=True):
                begin=time.perf_counter()
                result=payload(await session.call_tool(name,arguments=args))
                elapsed=round(time.perf_counter()-begin,4)
                timing.setdefault(name,[]).append(elapsed)
                if record:sequence.append({"tool":name,"input":normalize(args,working),
                                           "output":normalize(result,working)})
                print(f"RUN{number} {name} ok={result.get('ok')} elapsed={elapsed:.3f}s error={result.get('error',{}).get('code')}",flush=True)
                return result
            cat=await call("get_catalog",{})
            assert cat.get("ok") and cat["count"]>=70,cat
            assert len(json.dumps(cat,ensure_ascii=False)) < 20000, "get_catalog exceeds compact budget"
            assert all("params" not in x and "default_dimensions_cm" in x for x in cat["items"])
            one_family=await call("get_catalog",{"family":"sofa"},record=False)
            assert one_family.get("ok") and one_family["count"]>=1 and all(x["family"]=="sofa" for x in one_family["items"])
            schema=await call("get_item_schema",{"family":"sofa","form":"L_corner"})
            assert schema.get("ok") and "params" in schema["item"],schema
            if number==1:
                item_preview=await call("preview_item",{"family":"chair","form":"dining_wood","params":{}},record=False)
                assert item_preview.get("ok") and all(pathlib.Path(item_preview[k]).is_file() for k in ("image","glb")),item_preview
            space=json.loads((ROOT/"cases"/"spaces"/"01_l_living.json").read_text(encoding="utf-8"))
            space["id"]="task20_mcp_space"
            created=await call("create_space",{"params":space})
            assert created.get("ok"),created
            source=json.loads((ROOT/"cases"/"scenes"/"01_l_living_tea.json").read_text(encoding="utf-8"))
            scene=await call("create_scene",{"scene_id":"task20_mcp_scene","space":"task20_mcp_space",
                   "items":source["items"],"intent":source["intent"]})
            assert scene.get("ok") and scene.get("version"),scene
            first=await call("preview",{"scene_id":"task20_mcp_scene","quality":"preview"})
            assert first.get("ok") and pathlib.Path(first["images"]["plan"]).is_file() and pathlib.Path(first["images"]["interior"]).is_file(),first
            before={x["id"]:x for x in scene["items"]}
            steps=[
              ("add_item",{"scene_id":"task20_mcp_scene","item":{
                "id":"extra_plant","family":"plant","form":"floor_pot","params":{},
                "place":{"wall":"wall_C","along":100,"gap_cm":8}}},"extra_plant"),
              ("edit_item",{"scene_id":"task20_mcp_scene","item_id":"sofa_1","changes":{"params":{"fabric":"linen"}}},"sofa_1"),
              ("remove_item",{"scene_id":"task20_mcp_scene","item_id":"extra_plant"},"extra_plant")]
            isolation=[]
            for name,args,changed in steps:
                reply=await call(name,args)
                assert reply.get("ok") and reply.get("version"),reply
                after={x["id"]:x for x in reply["items"]}
                drift=[{"id":key,"field":field} for key in before.keys()&after.keys() if key!=changed
                       for field in ("position_cm","rotation_deg","params") if before[key][field]!=after[key][field]]
                isolation.append({"action":name,"changed":changed,"unrelated_drift":drift,"ok":not drift})
                assert not drift,drift
                before=after
            validated=await call("validate",{"scene_id":"task20_mcp_scene"})
            assert validated.get("ok"),validated
            second=await call("preview",{"scene_id":"task20_mcp_scene","quality":"preview"})
            assert second.get("ok") and pathlib.Path(second["images"]["interior"]).is_file(),second
            exported=await call("export",{"scene_id":"task20_mcp_scene"})
            assert exported.get("ok") and all(pathlib.Path(exported[k]).is_file() for k in ("glb","scene_json","dimensions")),exported
            sha=checksum(exported["glb"])
            invalid=[
              ("get_item_schema",{"family":"missing","form":"fake"}),
              ("add_item",{"scene_id":"task20_mcp_scene","item":{"id":"bad_size","family":"sofa","form":"L_corner","params":{"width":99999},"place":{"wall":"wall_E"}}}),
              ("add_item",{"scene_id":"task20_mcp_scene","item":{"id":"bad_wall","family":"lamp","form":"floor_tripod","params":{},"place":{"wall":"wall_Z"}}}),
              ("add_item",{"scene_id":"task20_mcp_scene","item":{"id":"bad_reference","family":"coffee_table","form":"round","params":{},"place":{"relative_to":"ghost"}}}),
              ("get_scene",{"scene_id":"no_such_scene"})]
            errors=[]
            for name,args in invalid:
                reply=await call(name,args)
                errors.append(reply.get("error",{}).get("code"))
                assert not reply.get("ok") and reply.get("error",{}).get("code"),reply
            alive=await call("list_scenes",{})
            assert alive.get("ok"),alive
            undo=await call("undo",{"scene_id":"task20_mcp_scene"})
            assert undo.get("ok"),undo
            digest=hashlib.sha256(json.dumps(sequence,ensure_ascii=False,
                sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()
            result={"run":number,"workdir":str(working),"tools":tool_names,"timing_s":timing,
                    "isolation":isolation,"negative_codes":errors,"preview":first,
                    "second_preview":second,"export":exported,
                    "glb_sha256":sha,"steps_hash":digest,"item_preview":item_preview}
            if number==1:
                eevee=await call("preview",{"scene_id":"task20_mcp_scene","quality":"eevee"},record=False)
                result["eevee_preview"]=eevee
                assert eevee.get("ok") and pathlib.Path(eevee["images"]["interior"]).is_file(),eevee
            return result

async def main():
    OUT.mkdir(parents=True,exist_ok=True)
    summary={"status":"running","batch":BATCH,"runs":[]}
    for number in (1,2,3):
        try:summary["runs"].append(await once(number))
        except Exception as exc:
            print("RUN_EXCEPTION",number,repr(exc),flush=True)
            summary["runs"].append({"run":number,"exception":repr(exc)})
        (OUT/"verify_mcp_results.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    hashes=[x.get("steps_hash") for x in summary["runs"]]
    glbs=[x.get("glb_sha256") for x in summary["runs"]]
    summary["json_deterministic"]=len(set(hashes))==1 and None not in hashes
    summary["glb_deterministic"]=len(set(glbs))==1 and None not in glbs
    summary["status"]="passed" if summary["json_deterministic"] and summary["glb_deterministic"] and all("exception" not in x for x in summary["runs"]) else "failed"
    (OUT/"verify_mcp_results.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("TEST_SUMMARY",json.dumps({"status":summary["status"],"json_sha256":hashes,"glb_sha256":glbs}),flush=True)
    if summary["status"]!="passed":raise SystemExit(1)

if __name__=="__main__":asyncio.run(main())
