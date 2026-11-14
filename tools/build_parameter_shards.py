#!/usr/bin/env python3
"""Immutable, per-Family parameter recipe shards for 30k–100k+ Form scale.

The runtime loads only a small semantic index and the selected Family shard.
Rebuild after a live Blender registry change; --verify is a release gate.
"""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from parameter_compiler import digest
def files(compiled:dict, source:dict)->dict[str,str]:
    families={}
    allfiles={}
    for family,profile in sorted(compiled["families"].items()):
        forms={key.split("/",1)[1]:value
               for key,value in sorted(compiled["forms"].items())
               if key.startswith(family+"/")}
        families[family]={"traits":profile["traits"],"shared":profile["shared"],
                          "forms":sorted(forms)}
        shard_bytes=json.dumps({
            "version":1,"family":family,"forms":forms,
        },sort_keys=True,ensure_ascii=False,separators=(",",":"))+"\n"
        allfiles[f"families/{family}.json"]=shard_bytes
        families[family]["shard_sha256"]=hashlib.sha256(shard_bytes.encode("utf8")).hexdigest()
    index={
        "schema_version":1,
        "source_sha256":digest(source),
        "source_git_commit":source.get("source_git_commit"),
        "source_blender_version":source.get("blender_version"),
        "source_native_param_count":source["native_param_count"],
        "compiled_sha256":digest(compiled),
        "global_parameters":compiled["global_parameters"],
        "traits":compiled["traits"],"families":families,
    }
    allfiles["index.v1.json"]=json.dumps(index,sort_keys=True,ensure_ascii=False,separators=(",",":"))+"\n"
    return allfiles
def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--source",type=Path,default=ROOT/"cloud/source_form_parameters.v1.json")
    cli.add_argument("--compiled",type=Path,default=ROOT/"cloud/compiled_parameter_registry.v1.json")
    cli.add_argument("--out",type=Path,default=ROOT/"cloud/parameter_registry")
    cli.add_argument("--verify",action="store_true")
    args=cli.parse_args()
    source=json.loads(args.source.read_text(encoding="utf8"))
    compiled=json.loads(args.compiled.read_text(encoding="utf8"))
    if compiled["source_sha256"]!=digest(source):raise ValueError("Source/compiled drift")
    expected=files(compiled,source)
    if args.verify:
        for rel,data in expected.items():
            file=args.out/rel
            if not file.is_file() or file.read_text(encoding="utf8")!=data:
                raise ValueError("Parameter shard stale: "+str(file))
    else:
        for rel,data in expected.items():
            file=args.out/rel
            file.parent.mkdir(parents=True,exist_ok=True)
            file.write_text(data,encoding="utf8")
    print(json.dumps({"status":"verified" if args.verify else "generated",
                      "family_shards":len(expected)-1,
                      "index_bytes":len(expected["index.v1.json"].encode()),
                      "total_bytes":sum(len(x.encode()) for x in expected.values())}))
if __name__=="__main__":main()
