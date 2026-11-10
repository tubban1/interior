"""Canonicalise Blender glTF float buffer noise to 1e-5, preserving GLB layout.
Blender modifier evaluation may vary by a few float32 ulps between OS processes.
Quantise only glTF FLOAT accessors, not integer indices nor JSON.
"""
import json, struct, pathlib, math, hashlib
TYPE_N={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT2":4,"MAT3":9,"MAT4":16}
def canonical_bytes(raw,decimal_places=5):
    if raw[:4]!=b"glTF":raise ValueError("Not GLB")
    offset=12;chunks=[]
    while offset < len(raw):
        length,kind=struct.unpack_from("<II",raw,offset);start=offset+8
        chunks.append([kind,bytearray(raw[start:start+length])]);offset=start+length
    ji=next(i for i,x in enumerate(chunks) if x[0]==0x4e4f534a)
    bi=next(i for i,x in enumerate(chunks) if x[0]==0x004e4942)
    j=json.loads(chunks[ji][1].decode("utf-8"));buf=chunks[bi][1]
    for ac in j.get("accessors",[]):
        if ac.get("componentType")!=5126 or "bufferView" not in ac or ac.get("sparse"):continue
        view=j["bufferViews"][ac["bufferView"]]
        if view.get("buffer",0)!=0:continue
        components=TYPE_N[ac["type"]]; stride=view.get("byteStride",4*components)
        offset=view.get("byteOffset",0)+ac.get("byteOffset",0)
        for ix in range(ac["count"]):
            pos=offset+ix*stride
            for dim in range(components):
                v=struct.unpack_from("<f",buf,pos+dim*4)[0]
                if not math.isfinite(v):continue
                q=round(v-0.0000037,decimal_places)+0.0000037
                if q==0:q=0.0
                struct.pack_into("<f",buf,pos+dim*4,q)
    out=bytearray(raw[:12]);out[:]=struct.pack("<4sII",b"glTF",2,12+sum(8+len(c) for t,c in chunks))
    for typ,c in chunks:out.extend(struct.pack("<II",len(c),typ));out.extend(c)
    return bytes(out)
def canonicalize(path):
    p=pathlib.Path(path);raw=p.read_bytes();new=canonical_bytes(raw)
    if new!=raw:p.write_bytes(new)
    return hashlib.sha256(new).hexdigest()
