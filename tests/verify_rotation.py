"""Four world-rotations: local front 45 cm from host world AABB edge."""
import json,math,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from interior_engine.solver.relations import resolve,bbox_xy
walls={"0":((500,0),(0,0)),"90":((0,500),(0,0)),"180":((0,0),(500,0)),"270":((0,0),(0,500))}
models={"sofa":{"bbox_cm":{"min":[-132.5,-121.5,0],"max":[132.5,43,80],"size":[265,164.5,80]},"metadata":{"mount":"floor"}},
"table":{"bbox_cm":{"min":[-45,-45,0],"max":[45,45,40],"size":[90,90,40]},"metadata":{"mount":"floor"}}}
results=[]
for direction,(a,b) in walls.items():
    wall={"id":"wall_A","start_cm":a,"end_cm":b,"length_cm":500,"openings":[]}
    space={"walls":[wall],"zones":[],"outline_cm":[[-1000,-1000],[1000,-1000],[1000,1000],[-1000,1000]],"parameters":{"ceiling":{"height_cm":300}}}
    scene={"items":[{"id":"sofa","family":"sofa","form":"L_corner","params":{},"place":{"wall":"wall_A","along":250}},
                    {"id":"table","family":"coffee_table","form":"round","params":{},"place":{"relative_to":"sofa","side":"front","distance_cm":45}}]}
    solved=resolve(scene,space,models)
    assert solved["ok"],solved["errors"]
    ids={it["id"]:it for it in solved["items"]}
    host=ids["sofa"];table=ids["table"]
    angle=math.radians(host["rotation_deg"])
    vec=(math.sin(angle),-math.cos(angle))
    h=bbox_xy(models["sofa"],host["rotation_deg"])
    g=bbox_xy(models["table"],table["rotation_deg"])
    center_delta=sum((table["position_cm"][i]-host["position_cm"][i])*vec[i] for i in range(2))
    half_h=(abs(vec[0])*h[0]+abs(vec[1])*h[1])/2
    half_g=(abs(vec[0])*g[0]+abs(vec[1])*g[1])/2
    gap=center_delta-half_h-half_g
    results.append({"rotation_deg":host["rotation_deg"],"requested_cm":45,"actual_gap_cm":round(gap,4),"error_cm":round(abs(gap-45),4)})
dest=ROOT/"output"/"task20"/"rotation_4way.json"
dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
print(json.dumps(results))
if len({x["rotation_deg"] for x in results})!=4 or any(x["error_cm"]>=1 for x in results):raise SystemExit(1)
