"""Local-only synthetic UI harness. Never a production design API."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import copy
import json
from urllib.parse import urlsplit
from tests.test_unified_house_scene import house
from tests.test_house_straight_stairs import stair_house
from wholehome.house_scene import build as build_house

ROOT = Path(__file__).resolve().parents[1] / "cloud"
HAND = "imp_" + "0"*32
WIDTH, DEPTH = 800, 400
ROOM = {"id":"living","name":"Living room","function":"living","outline_cm":[[0,0],[400,0],[400,400],[0,400]],"net_area_m2":16.0}
ROOM2 = {"id":"study","name":"Study","function":"study","outline_cm":[[400,0],[800,0],[800,400],[400,400]],"net_area_m2":16.0}
def w(id,kind,a,b,opens=[]):
    import math
    return {"id":id,"kind":kind,"start_cm":a,"end_cm":b,
            "length_cm":math.dist(a,b),"thickness_cm":20,"openings":opens}
WALLS = [
 w("W1","exterior",[0,0],[800,0]),
 w("W2","exterior",[800,0],[800,400]),
 w("W3","exterior",[800,400],[0,400]),
 w("W4","exterior",[0,400],[0,0]),
 w("W5","interior",[400,0],[400,400],
   [{"id":"D1","type":"door","offset_cm":130,"width_cm":100,
     "sill_cm":0,"height_cm":210,
     "centerline_cm":[[400,130],[400,230]],"spaces":["living","study"]}]),
]
ITEM = {"id":"sofa_01","room_id":"living","family":"sofa","form":"two_seat",
        "position_cm":[200,175,0],"extent_xy_cm":[160,90],
        "rotation_deg":0,"editable":True,
        "glb_url":"https://invalid.example/nonexistent.glb"}
DATA = {
 "schema":"interior.wholehome.scene.v2","plan_id":"test_qa_only",
 "project_id":"qa_only","revision":2,"rooms":[ROOM,ROOM2],
 "walls":WALLS,"items":[ITEM],"openings":[WALLS[-1]["openings"][0]],
 "ceiling_height_cm":270,
 "validation":{"ok":True,"gates":[{"id":"G1","pass":True}]},
 "asset_gaps":[],"door_swing":{"doors":[]},
}
SINGLE_WALLS = [
 w("wall_1","exterior",[0,0],[600,0]),
 w("wall_2","exterior",[600,0],[600,400]),
 w("wall_3","exterior",[600,400],[0,400]),
 w("wall_4","exterior",[0,400],[0,0]),
]
SINGLE = {
 "ok":True, "title":"QA Room", "expires_at":"2026-12-29T00:00:00Z",
 "layout":{"outline_cm":[[0,0],[600,0],[600,400],[0,400]],
 "walls":SINGLE_WALLS,
 "parameters":{"room_function":"living","ceiling":{"height_cm":270},
 "surfaces":{"floor":{"color":"#c3aa8b"},"wall":{"color":"#e9e2d2"}}}},
 "solution":{"items":[{"id":"room_sofa","family":"sofa","form":"two_seat",
 "position_cm":[230,150,0],"extent_xy_cm":[180,90],"rotation_deg":0,
 "glb_url":"https://invalid.example/nonexistent.glb"}]},
}
def editor_html():
    # Test exactly the advertised native unified-MCP resource, not the raw
    # V2 template. In particular the tool calls become get_scene/get_design
    # and edit_design/undo_design in the actual ChatGPT plugin card.
    import asyncio
    from pydantic import AnyUrl
    from unified_mcp import create_server, EDITOR_URI
    service=create_server("https://interior.world2.co")
    return asyncio.run(service.read_resource(AnyUrl(EDITOR_URI)))[0].content
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        if "404" in fmt % args: print("HTTP error",fmt%args)
    def send(self, body, kind="text/html", csp=None):
        if isinstance(body,str):body=body.encode("utf8")
        self.send_response(200)
        self.send_header("Content-Type",kind)
        self.send_header("Cache-Control","no-store")
        if csp:self.send_header("Content-Security-Policy",csp)
        self.send_header("Content-Length",str(len(body)))
        self.end_headers();self.wfile.write(body)
    def do_GET(self):
        url=urlsplit(self.path).path
        if url=="/editor":return self.send(editor_html())
        if url=="/sandbox-editor":
            blob="https://vlwyg51hasygvszb.public.blob.vercel-storage.com"
            return self.send(editor_html(),csp=f"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob: https://interior.world2.co {blob}; connect-src {blob}; base-uri 'none'; form-action 'none'")
        if url=="/sandbox-host":
            return self.send("""<!doctype html><html><meta charset="utf-8"><iframe id="card" sandbox="allow-scripts" src="/sandbox-editor" style="border:0;width:100%;height:95vh"></iframe><script>
            const frame=document.getElementById('card');
            window.addEventListener('message',e=>{if(e.source!==frame.contentWindow)return;const m=e.data;if(m.method==='ui/initialize')frame.contentWindow.postMessage({jsonrpc:'2.0',id:m.id,result:{hostContext:{locale:'en-US'}}},'*');if(m.method==='ui/request-display-mode')frame.contentWindow.postMessage({jsonrpc:'2.0',id:m.id,result:{mode:'fullscreen'}},'*');});
            window.deliver=(payload)=>frame.contentWindow.postMessage({jsonrpc:'2.0',method:'ui/notifications/tool-result',params:{structuredContent:payload}},'*');
            window.locale=(locale)=>frame.contentWindow.postMessage({jsonrpc:'2.0',method:'ui/notifications/host-context-changed',params:{locale}},'*');
            </script></html>""")
        if url in ("/api/preview-room","/api/preview-home"):
            import unified_design as u
            from tests.test_unified_design_core import brief
            b=brief(furnished=True) if url.endswith("room") else dict(schema="interior.design.brief.v1",scope="home",home={"schema":"interior.wholehome.brief.v0","target_area_m2":200,"rooms":{"entry":1,"living":1,"dining":1,"kitchen":1,"master_bedroom":1,"bedroom":3,"bathroom":2},"variants":3})
            result=u.plan_design(b)
            # Retain exact real native render projection; omit planning diagnostics in the test transport only.
            return self.send(json.dumps({k:v for k,v in result.items() if k in ("ok","schema","scope","saved","previews","error")}),"application/json")
        if url=="/api/house":return self.send(json.dumps(build_house(house(with_pillar=True))),"application/json")
        if url in ("/api/fixture-house","/api/fixture-house-updated","/api/fixture-house-opening"):
            from tests.test_house_fixtures import site
            source=site()
            if url.endswith(("-updated","-opening")):source["storeys"][0]["furniture"][0]["position_cm"]=[380,650]
            if url.endswith("-opening"):source["storeys"][0]["facade_openings"][0]["offset_cm"]=120
            return self.send(json.dumps(build_house(source)),"application/json")
        if url=="/api/furnished-house":
            from tests.test_house_published_furniture import furnished
            from tests.test_house_facade_clearance import opening
            site=furnished();site["storeys"][0]["facade_openings"]=[opening()]
            return self.send(json.dumps(build_house(site)),"application/json")
        if url=="/api/stairhouse":return self.send(json.dumps(build_house(stair_house())),"application/json")
        if url=="/api/house-updated":
            site=house(with_pillar=True)
            next(s for s in site["storeys"] if s["id"]=="upper")["elevation_cm"]=320
            return self.send(json.dumps(build_house(site)),"application/json")
        if url=="/view/test":return self.send((ROOT/"ui/viewer.html").read_bytes())
        if url=="/v2/view/"+HAND:return self.send((ROOT/"ui/wholehome.html").read_bytes())
        if url.startswith("/api/view/"):
            return self.send(json.dumps(SINGLE),"application/json")
        if url.startswith("/api/v2/scene/"):
            return self.send(json.dumps(DATA),"application/json")
        if url in ("/favicon.png","/logo.png"):
            return self.send((ROOT/"ui"/url[1:]).read_bytes(),"image/png")
        if url in ("/viewer.css","/viewer.js","/wholehome-viewer.js",
                   "/interior-ui-core.js","/interior-navigation.js","/item_appearance.js","/interior-three-runtime.js"):
            return self.send((ROOT/"public"/url[1:]).read_bytes(),
                 "text/css" if url.endswith(".css") else "application/javascript")
        self.send_error(404,"Not found")
if __name__=="__main__":
    ThreadingHTTPServer(("127.0.0.1",int(__import__("os").environ.get("INTERIOR_UI_QA_PORT","8819"))),Handler).serve_forever()
