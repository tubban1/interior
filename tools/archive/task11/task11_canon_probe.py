import pathlib,json,collections,sys,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from task11_canonical_glb import canonical_bytes
base=pathlib.Path(__file__).resolve().parents[1]
rows=json.loads((base/"output/task11/runs.json").read_text(encoding="utf8"))
group=collections.defaultdict(list)
for a in rows:
    p=pathlib.Path(a["path"])/"item.glb";group[a["family"]+"/"+a["form"]].append(hashlib.sha256(canonical_bytes(p.read_bytes())).hexdigest())
bad={k:v for k,v in group.items() if len(set(v))>1}
print("CANONICAL_TEST",len(group),"forms","PASS",len(group)-len(bad),"FAIL",len(bad))
for key,val in bad.items():print("BAD",key,[x[:16] for x in val])
