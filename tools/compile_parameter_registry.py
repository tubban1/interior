#!/usr/bin/env python3
"""P1: losslessly compile 223+ Blender Form definitions into reusable profiles.

With --verify, ensure the checked-in compiler result and all native forms
match the source exactly. No Blender run, network, or model publish.
"""
from __future__ import annotations
import argparse,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from parameter_compiler import compile_registry,resolve,canonical,digest
def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--source",type=Path,default=ROOT/"cloud/source_form_parameters.v1.json")
    cli.add_argument("--out",type=Path,default=ROOT/"cloud/compiled_parameter_registry.v1.json")
    cli.add_argument("--verify",action="store_true")
    a=cli.parse_args()
    source=json.loads(a.source.read_text(encoding="utf-8"))
    compiled=compile_registry(source)
    for f in source["forms"]:
        if resolve(compiled,f["family"],f["form"])!=f["params"]:
            raise ValueError("Source Form compile drift: "+f["family"]+"/"+f["form"])
    payload=json.dumps(compiled,sort_keys=True,ensure_ascii=False,indent=2)+"\n"
    if a.verify:
        if not a.out.is_file() or a.out.read_text(encoding="utf-8")!=payload:
            raise ValueError("Compiled parameter registry is stale")
    else:
        a.out.write_text(payload,encoding="utf-8")
    print(json.dumps({"status":"verified" if a.verify else "compiled",
        **compiled["metrics"],"json_bytes":len(payload.encode("utf-8")),
        "sha256":digest(compiled)},sort_keys=True))
    return 0
if __name__=="__main__":raise SystemExit(main())
