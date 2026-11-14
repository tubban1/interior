"""Crash-detectable, rollback-capable multi-file registry update.

Git operations and CI remain the final publication boundary. An interrupted
local apply is never silently interpreted as valid. recover-source restores
the backed-up previous registry.
"""
from __future__ import annotations
import json,os,shutil,uuid
from pathlib import Path

MARKER=".parameter_apply.pending"

def apply(root:Path,files:dict[Path,str]):
    cloud=root/"cloud"
    marker=cloud/MARKER
    if marker.exists():
        raise ValueError("Previous registry update incomplete; run onboard_model.py recover-source")
    tx=root/"output/onboarding/transactions"/("txn-"+uuid.uuid4().hex)
    stage=tx/"new"
    backups=tx/"backup"
    inventory=[]
    for target,body in sorted(files.items(),key=lambda x:str(x[0])):
        target=target.resolve()
        if not target.is_relative_to(cloud.resolve()):
            raise ValueError("Parameter update path outside Interior cloud/")
        rel=target.relative_to(cloud.resolve())
        prepared=stage/rel
        prepared.parent.mkdir(parents=True,exist_ok=True)
        prepared.write_text(body,encoding="utf-8")
        if target.exists():
            backup=backups/rel
            backup.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(target,backup)
        inventory.append({"relative":rel.as_posix(),"original_exists":target.exists()})
    tx.mkdir(parents=True,exist_ok=True)
    state={"schema_version":1,"backup":str(tx),"files":inventory}
    marker.write_text(json.dumps(state,sort_keys=True)+"\n",encoding="utf8")
    try:
        for row in inventory:
            rel=Path(row["relative"])
            target=cloud/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            os.replace(stage/rel,target)
        for target,body in files.items():
            if target.read_text(encoding="utf8")!=body:
                raise ValueError("Parameter update readback mismatch: "+str(target))
        marker.unlink()
        shutil.rmtree(tx)
    except Exception:
        recover(root)
        raise

def recover(root:Path):
    marker=root/"cloud"/MARKER
    if not marker.is_file():
        raise ValueError("No interrupted parameter update to recover")
    state=json.loads(marker.read_text(encoding="utf8"))
    tx=Path(state["backup"]).resolve()
    allowed=(root/"output/onboarding/transactions").resolve()
    if not tx.is_relative_to(allowed):
        raise ValueError("Unsafe registry recovery path")
    for entry in state["files"]:
        relative=Path(entry["relative"])
        target=(root/"cloud"/relative).resolve()
        if not target.is_relative_to((root/"cloud").resolve()):
            raise ValueError("Unsafe registry recovery target")
        if entry["original_exists"]:
            source=tx/"backup"/relative
            if not source.is_file():
                raise ValueError("Missing backed-up metadata; manual recovery required")
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(source,target)
        else:
            target.unlink(missing_ok=True)
    marker.unlink()
    shutil.rmtree(tx)
    return {"status":"restored_previous_registry","recovered_files":len(state["files"])}
