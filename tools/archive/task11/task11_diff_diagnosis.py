import pathlib,struct,json,collections,math
BASE=pathlib.Path(__file__).resolve().parents[1]
runs=json.loads((BASE/"output/task11/runs_serial.json").read_text(encoding="utf8"))
groups=collections.defaultdict(list)
for r in runs: groups[r["family"]+"/"+r["form"]].append(r)
TY={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
def parts(path):
  raw=path.read_bytes()
  n,typ=struct.unpack_from("<II",raw,12)
  j=json.loads(raw[20:20+n]); pos=20+n
  bn,bt=struct.unpack_from("<II",raw,pos); assert bt==0x4e4942
  return j,memoryview(raw)[pos+8:pos+8+bn]
for key in ["sofa/L_corner","table/round","cabinet/tv_console","armchair/lounge","bed/platform","wardrobe/sliding"]:
 a=groups[key]
 j1,b1=parts(pathlib.Path(a[0]["path"])/"item.glb")
 j2,b2=parts(pathlib.Path(a[1]["path"])/"item.glb")
 print("\n",key,"json equal",j1==j2,"bin lengths",len(b1),len(b2))
 diffs=collections.defaultdict(lambda:[0,0,0.0])
 for ix,(ac1,ac2) in enumerate(zip(j1["accessors"],j2["accessors"])):
  if ac1.get("componentType")!=5126 or "bufferView" not in ac1:continue
  vv1=j1["bufferViews"][ac1["bufferView"]];vv2=j2["bufferViews"][ac2["bufferView"]]
  n=TY[ac1["type"]];stride1=vv1.get("byteStride",n*4);stride2=vv2.get("byteStride",n*4)
  for v in range(ac1["count"]):
   for c in range(n):
    p1=vv1.get("byteOffset",0)+ac1.get("byteOffset",0)+stride1*v+c*4
    p2=vv2.get("byteOffset",0)+ac2.get("byteOffset",0)+stride2*v+c*4
    y1=struct.unpack_from("<f",b1,p1)[0];y2=struct.unpack_from("<f",b2,p2)[0]
    if y1!=y2:
     x=diffs[ac1["type"]];x[0]+=1;x[1]+=abs(y1-y2)>.00001;x[2]=max(x[2],abs(y1-y2))
 print("diffs",dict(diffs))
 # attribute purpose by use
 usages=collections.defaultdict(list)
 for m in j1["meshes"]:
  for p in m["primitives"]:
   for name,idx in p["attributes"].items():usages[idx].append(name)
 print("diff by attr",[(idx,list(set(usages[idx])),list(diffs.values())[0]) for idx in []])
