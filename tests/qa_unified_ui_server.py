"""Local-only synthetic UI harness. Never a production design API."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json
from urllib.parse import urlsplit
from tests.test_unified_house_scene import house
from tests.test_house_stair_geometry import stair_site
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
    html=(ROOT/"wholehome/ui/wholehome-card-v1.html").read_text()
    for marker, filename in (
      ("/* INTERIOR_SHARED_UI_CORE */","public/interior-ui-core.js"),
      ("/* INTERIOR_SHARED_NAVIGATION */","public/interior-navigation.js"),
      ("/* INTERIOR_SHARED_HOUSE_TRAVERSE */","public/interior-house-traverse.js"),
      ("/* INTERIOR_SHARED_HOUSE_VIEW */","public/interior-house-view.js")):
        html=html.replace(marker,(ROOT/filename).read_text())
    return html
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        if "404" in fmt % args: print("HTTP error",fmt%args)
    def send(self, body, kind="text/html"):
        if isinstance(body,str):body=body.encode("utf8")
        self.send_response(200)
        self.send_header("Content-Type",kind)
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers();self.wfile.write(body)
    def do_GET(self):
        url=urlsplit(self.path).path
        if url=="/editor":return self.send(editor_html())
        if url=="/editor-unified":
            html=editor_html()
            for old,new in (('"get_home_scene"','"get_scene"'),
                            ('"get_home"','"get_design"'),
                            ('"edit_home"','"edit_design"'),
                            ('"undo_home"','"undo_design"')):
                html=html.replace(old,new)
            return self.send(html)
        if url=="/api/house/saved":
            source=stair_site()
            scene=build_house(source)
            scene.update({"saved":True,"editable":True,
                          "project_id":"imp_"+"1"*32,"revision":1,
                          "edit_source":source})
            return self.send(json.dumps(scene),"application/json")
        if url=="/api/house":return self.send(json.dumps(build_house(house(with_pillar=True))),"application/json")
        if url=="/api/stair-house":return self.send(json.dumps(build_house(stair_site())),"application/json")
        if url=="/view/test":return self.send((ROOT/"ui/viewer.html").read_bytes())
        if url=="/v2/view/"+HAND:return self.send((ROOT/"ui/wholehome.html").read_bytes())
        if url.startswith("/api/view/"):
            return self.send(json.dumps(SINGLE),"application/json")
        if url.startswith("/api/v2/scene/"):
            return self.send(json.dumps(DATA),"application/json")
        if url in ("/favicon.png","/logo.png"):
            return self.send((ROOT/"ui"/url[1:]).read_bytes(),"image/png")
        if url in ("/viewer.css","/viewer.js","/wholehome-viewer.js",
                   "/interior-ui-core.js","/interior-navigation.js","/item_appearance.js"):
            return self.send((ROOT/"public"/url[1:]).read_bytes(),
                 "text/css" if url.endswith(".css") else "application/javascript")
        self.send_error(404,"Not found")
if __name__=="__main__":
    ThreadingHTTPServer(("127.0.0.1",int(__import__("os").environ.get("INTERIOR_UI_QA_PORT","8819"))),Handler).serve_forever()
