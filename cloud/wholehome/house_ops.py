"""Strict structural edits for one stored House, never a V1 Room operation.

Every update is a pure plan transformation. The project store then re-audits
the ENTIRE building, connectors, slab holes and mandatory source geometry
before any write; unaffected levels must retain byte-identical digests.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math

from .furnish import engine

CloudError=engine.CloudError
SCOPE="interior.house.plan.v1"
KINDS=frozenset({
    "house_set_level_elevation", "house_set_level_envelope",
    "house_set_level_voids", "house_set_level_fixed_obstacles", "house_set_room_layout", "house_set_facade_openings", "house_set_furniture", "house_set_fixtures",
    "house_set_vertical_connection", "house_remove_vertical_connection",
    "house_set_stair_run", "house_remove_stair_run",
})


def _bad(message):
    raise CloudError("INVALID_HOUSE_OPERATION", message)


def _level(plan, sid):
    if type(sid) is not str:
        _bad("level_id must be a level identifier")
    for level in plan["site"]["storeys"]:
        if level.get("id")==sid:
            return level
    raise CloudError("HOUSE_LEVEL_NOT_FOUND", "House level was not found", reference=sid)


def _connection(plan, cid):
    if type(cid) is not str:
        _bad("connection_id must be a connection identifier")
    for connection in plan["site"].get("vertical_connections",[]):
        if connection.get("id")==cid:
            return connection
    raise CloudError("HOUSE_CONNECTOR_NOT_FOUND", "Connector was not found", reference=cid)


def _linked(plan, sid):
    return {c.get("from") if c.get("to")==sid else c.get("to")
            for c in plan["site"].get("vertical_connections",[])
            if sid in (c.get("from"),c.get("to"))}


def _require_keys(op, keys):
    if set(op)-keys:
        _bad("Unexpected House operation fields: "+", ".join(sorted(set(op)-keys)))


def _confirm(op):
    if op.get("confirm_geometry_change") is not True:
        raise CloudError("HOUSE_STRUCTURAL_CHANGE_REQUIRES_CONFIRMATION",
                         "Structural House geometry changes require explicit confirmation")


def apply(plan, op):
    if plan.get("schema")!=SCOPE or plan.get("plan_scope") not in {"house","room","home","project"}:
        _bad("Analytic structural edits require an analytic site project")
    if not isinstance(op,dict) or op.get("kind") not in KINDS:
        _bad("Unsupported House edit; cannot bypass real-world geometry audit")
    new=copy.deepcopy(plan)
    kind=op["kind"]
    _confirm(op)
    if kind=="house_set_level_elevation":
        _require_keys(op,{"kind","level_id","elevation_cm","confirm_geometry_change"})
        value=op.get("elevation_cm")
        if type(value) not in (int,float) or not math.isfinite(value):
            _bad("elevation_cm must be finite")
        level=_level(new,op.get("level_id"))
        level["elevation_cm"]=float(value)
        affected=_linked(new,level["id"])|{level["id"]}
    elif kind in ("house_set_level_envelope","house_set_level_voids",
                  "house_set_level_fixed_obstacles"):
        field={"house_set_level_envelope":"envelope",
               "house_set_level_voids":"voids",
               "house_set_level_fixed_obstacles":"fixed_obstacles"}[kind]
        _require_keys(op,{"kind","level_id",field,"confirm_geometry_change"})
        value=op.get(field)
        if (field=="envelope" and not isinstance(value,dict)) or (
                field!="envelope" and not isinstance(value,list)):
            _bad(field+" must be an explicitly supplied geometry object/list")
        level=_level(new,op.get("level_id"))
        level[field]=copy.deepcopy(value)
        affected=(_linked(new,level["id"])|{level["id"]} if field in
                  ("envelope","voids") else {level["id"]})
    elif kind=="house_set_fixtures":
        _require_keys(op,{"kind","level_id","fixtures","confirm_geometry_change"})
        if not isinstance(op.get("fixtures"),list):_bad("Explicit fixtures array required")
        level=_level(new,op.get("level_id"));level["fixtures"]=copy.deepcopy(op["fixtures"]);affected={level["id"]}
    elif kind=="house_set_furniture":
        _require_keys(op,{"kind","level_id","furniture","confirm_geometry_change"})
        if not isinstance(op.get("furniture"),list):
            _bad("Explicit furniture array required")
        level=_level(new,op.get("level_id"))
        level["furniture"]=copy.deepcopy(op["furniture"])
        affected={level["id"]}
    elif kind=="house_set_facade_openings":
        _require_keys(op,{"kind","level_id","facade_openings","confirm_geometry_change"})
        if not isinstance(op.get("facade_openings"),list):
            _bad("Explicit facade_openings array required")
        level=_level(new,op.get("level_id"))
        level["facade_openings"]=copy.deepcopy(op["facade_openings"])
        affected={level["id"]}
    elif kind=="house_set_room_layout":
        _require_keys(op,{"kind","level_id","room_layout","confirm_geometry_change"})
        if not isinstance(op.get("room_layout"),dict):
            _bad("Explicit room_layout required")
        level=_level(new,op.get("level_id"))
        level["room_layout"]=copy.deepcopy(op["room_layout"])
        affected={level["id"]}
    elif kind=="house_set_vertical_connection":
        _require_keys(op,{"kind","connection","confirm_geometry_change"})
        connection=op.get("connection")
        if not isinstance(connection,dict) or type(connection.get("id")) is not str:
            _bad("Whole connection with id is required")
        connections=new["site"]["vertical_connections"]
        old=next((x for x in connections if x.get("id")==connection["id"]),None)
        affected={connection.get("from"),connection.get("to")}
        if old:affected.update({old.get("from"),old.get("to")})
        connections[:]=[x for x in connections if x.get("id")!=connection["id"]]
        connections.append(copy.deepcopy(connection))
    elif kind=="house_remove_vertical_connection":
        _require_keys(op,{"kind","connection_id","confirm_geometry_change"})
        old=_connection(new,op.get("connection_id"))
        affected={old["from"],old["to"]}
        new["site"]["vertical_connections"]=[
            x for x in new["site"]["vertical_connections"] if x.get("id")!=old["id"]]
    elif kind in ("house_set_stair_run","house_remove_stair_run"):
        allowed={"kind","connection_id","confirm_geometry_change"}
        if kind=="house_set_stair_run":allowed.add("stair_run")
        _require_keys(op,allowed)
        target=_connection(new,op.get("connection_id"))
        if target.get("kind")!="stair":
            _bad("Only real stair connectors accept a straight stair run")
        if kind=="house_set_stair_run":
            if not isinstance(op.get("stair_run"),dict):
                _bad("Explicit stair_run geometry is required")
            target["stair_run"]=copy.deepcopy(op["stair_run"])
        else:target.pop("stair_run",None)
        affected={target["from"],target["to"]}
    else:
        _bad("Unsupported House operation")
    # Never save a site without checking its original requirements again.
    return new,affected,None


def level_digests(plan):
    site=plan["site"]
    shared={"schema":site.get("schema"),"jurisdiction":site.get("jurisdiction"),
            "required_features":site.get("required_features"),
            "required_outline_kind":plan.get("required_outline_kind"),"analytic_requirements":plan.get("analytic_requirements"),"design_scope":plan.get("plan_scope")}
    out={}
    for level in site["storeys"]:
        sid=level["id"]
        touching=[x for x in site.get("vertical_connections",[])
                  if x.get("from")==sid or x.get("to")==sid]
        body={"level":level,"connections":sorted(touching,key=lambda x:x["id"]),
              "global":shared}
        encoded=json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,
                           allow_nan=False)
        out[sid]=hashlib.sha256(encoded.encode("utf8")).hexdigest()
    return out
