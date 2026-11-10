import pathlib,json,struct,collections
p=pathlib.Path(__file__).resolve().parents[1]/"output"/"items"
t=im=uv=0
for file in p.glob("*/item.glb"):
 b=file.read_bytes()
 n=struct.unpack_from("<I",b,12)[0]
 j=json.loads(b[20:20+n])
 t+=len(j.get("textures",[]));im+=len(j.get("images",[]))
 uv+=sum(any(x.startswith("TEXCOORD") for x in prim.get("attributes",{})) for mesh in j.get("meshes",[]) for prim in mesh.get("primitives",[]))
print("TEXTURE_CHECK",{"files":len(list(p.glob("*/item.glb"))),"textures":t,"images":im,"primitives_with_uv":uv})
