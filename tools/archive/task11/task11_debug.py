from pathlib import Path
import json, collections, struct, hashlib, difflib
b=Path(__file__).resolve().parents[1]
r=json.loads((b/'output/task11/runs.json').read_text(encoding='utf8'))
groups=collections.defaultdict(list)
for x in r:groups[x['family']+'/'+x['form']].append(x)
bad=[]
for k,a in sorted(groups.items()):
    gg=[x['sha256_glb'] for x in a];jj=[x['sha256_json'] for x in a]
    if len(set(gg))>1 or len(set(jj))>1:bad.append(k);print(k,'GLB',len(set(gg)),[x[:12] for x in gg],'JSON',len(set(jj)),[x[:12] for x in jj])
print('BAD',len(bad),'JSON_BAD',sum(len(set(x['sha256_json'] for x in groups[k]))>1 for k in bad))
if bad:
    p=[Path(x['path'])/'item.glb' for x in groups[bad[0]]]
    chunks=[]
    for path in p:
        z=path.read_bytes(); length,typ=struct.unpack('<II',z[12:20]);chunks.append((z[:20],z[20:20+length],z[20+length:]))
    print('SAMPLE',bad[0]);print('HEADER_SAME',len(set(x[0] for x in chunks)),'JSON_SAME',len(set(x[1] for x in chunks)),'BIN_SAME',len(set(x[2] for x in chunks)))
    if len(set(x[1] for x in chunks))>1:
        a=json.loads(chunks[0][1]);bb=json.loads(chunks[1][1]);
        for field in a:
            if a.get(field)!=bb.get(field):print('JSON_DIFF_FIELD',field,str(a.get(field))[:600],str(bb.get(field))[:600])
    z1=chunks[0][2];z2=chunks[1][2]
    print('BIN_LEN',len(z1),len(z2),'DIFF_FIRST',[(i,z1[i],z2[i]) for i in range(min(len(z1),len(z2))) if z1[i]!=z2[i]][:15])
