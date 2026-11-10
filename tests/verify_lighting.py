"""B2 API + deterministic parameter tests. Blender -b -t 1 --python tests/verify_lighting.py -- --run N"""
import bpy, json, sys, pathlib, hashlib
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from interior_engine.render.lighting import apply_preset,apply_camera
OUT=ROOT/"output"/"task20"/"verify_lighting";OUT.mkdir(exist_ok=True,parents=True)
run=int(sys.argv[sys.argv.index("--")+2]) if "--" in sys.argv else 1
ctx={"bounds_cm":[[-220,-175,0],[220,175,275]],
     "windows":[{"center_cm":[0,175,155],"normal":[0,1,0],"width_cm":150,"height_cm":110}],
     "ceiling_height_cm":275,"orientation_deg":25,
     "lamps":[{"id":"lamp_table","position_cm":[30,10,112],"kind":"table"},
              {"id":"lamp_floor","position_cm":[-150,90,165],"kind":"floor"},
              {"id":"lamp_pendant","position_cm":[10,-40,210],"kind":"pendant"}]}
def clear():
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
def snap():
    result={}
    for ob in sorted(bpy.data.objects,key=lambda ob:ob.name):
        if ob.name.startswith("B2_") and ob.type in ("LIGHT","CAMERA"):
            d={"type":ob.type,"pos":[round(v,8) for v in ob.location],
               "rot":[round(v,8) for v in ob.rotation_euler]}
            if ob.type=="LIGHT":
                d["energy"]=round(ob.data.energy,7);d["color"]=[round(v,7) for v in ob.data.color]
            else:d.update({"lens":round(ob.data.lens,5),"ortho":round(ob.data.ortho_scale,5),"shift":round(ob.data.shift_y,6)})
            result[ob.name]=d
    return result
record={}; failures=[]
for furnished in (False,True):
    for preset in ("morning","daylight","evening","night"):
        clear()
        if furnished:
            bpy.ops.mesh.primitive_cube_add(size=1,location=(.1,.2,.5))
            bpy.context.object.name="furniture_sample"
        c=ctx if furnished else {"bounds_cm":[[-200,-150,0],[200,150,260]],
                                   "ceiling_height_cm":260,"windows":[],"lamps":[],"orientation_deg":0}
        try:
            info=apply_preset(preset,c)
            for view in ("plan","corner_wide","eye_level"):
                name=apply_camera(view,c)
                if name not in bpy.data.objects:raise AssertionError("missing camera")
                if bpy.context.scene.camera.name!=name:raise AssertionError("inactive camera")
                record[("furnished" if furnished else "empty")+"/"+preset+"/"+view]=snap()
        except Exception as e:
            failures.append([furnished,preset,type(e).__name__,str(e)])
payload={"run":run,"passes":len(record),"failures":failures,"data":record}
output=OUT/("verify_run_%02d.json"%run)
output.write_text(json.dumps(payload,sort_keys=True,ensure_ascii=False,indent=2),encoding="utf8")
hashv=hashlib.sha256(json.dumps(record,sort_keys=True,separators=(",",":")).encode()).hexdigest()
print("B2_VERIFY",json.dumps({"run":run,"passed":len(record),"failed":len(failures),"params_sha256":hashv}))
if failures:raise SystemExit(2)
