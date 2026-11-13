"""Render the current 500-family Stage-1 worklist (no legacy S1/S2 queue)."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[2]
plan=json.loads((ROOT/"catalog/execution_worklist.v1.json").read_text(encoding="utf8"))
tasks=plan["tasks"]
counts=plan["counts_by_state"]
names=json.loads((ROOT/"catalog/home_inventory_open_world.v4.json").read_text(encoding="utf8"))
labels={x["family_id"]:x.get("name_zh",x["family_id"]) for x in names["families"]}
lines=[
"# Interior / First 500 family models - current execution list",
"",
"Canonical Stage-0 source: catalog/home_inventory_open_world.v4.json",
"Canonical Stage-1 dispatch input: catalog/execution_worklist.v1.json",
"",
"These are 500 newly prioritized Family first-form model TARGETS, not 500 built assets.",
"No task is dispatched, no model is reviewed Ready and none is cloud-published by this plan.",
"",
"## Current counts",
"",
f"- Total currently named Family universe: **{plan['family_universe_count']}**.",
f"- Selected: **{plan['target_count']}** unique first-form Family targets.",
f"- Authoring candidates (pending form preflight): **{counts.get('authoring_candidate',0)}**.",
f"- Blocked pending Form topology: **{counts.get('blocked_form_definition',0)}**.",
f"- Blocked pending geometry foundation: **{counts.get('blocked_geometry_foundation',0)}**.",
f"- Production capacity target: **{plan['target_per_night']} / night** for **{plan['planned_nights']}** planned nights.",
"",
"## Planned batches",
"",
"| Night | Selected | Authoring candidate | Form definition blocker | Geometry blocker |",
"|---:|---:|---:|---:|---:|",
]
for n in range(1,plan["planned_nights"]+1):
    group=[t for t in tasks if t["night_target"]==n]
    count=lambda s:sum(t["state"]==s for t in group)
    lines.append(f"| {n} | {len(group)} | {count('authoring_candidate')} | {count('blocked_form_definition')} | {count('blocked_geometry_foundation')} |")
lines += [
    "",
    "## Detailed execution targets",
    "",
    "A source Form proposal is not permission to dispatch an unverified model.",
    "Every attempt must keep task_id, exact contract SHA, immutable GLB SHA, model QA evidence and independent vision review.",
    "",
    "| Rank | Target Night | Family | Chinese label | First Form | Current Stage-1 state | Dependencies |",
    "|---:|---:|---|---|---|---|---|",
]
for t in tasks:
    lines.append("| {} | {} | {} | {} | {} | {} | {} |".format(
        t["rank"],t["night_target"],t["family_id"],
        str(labels[t["family_id"]]).replace("|","/"),
        t["first_form"] or "not defined",t["state"],
        ", ".join(t["dependencies"])))
lines+=["","Stage lifecycle: 0 Family Catalog, 1 Worklist, 2 Execution, 3 independent Vision QA/Optimize/Ready, 4 Publish.",
        "Canonical description: docs/INTERIOR_FIVE_STAGE_PIPELINE_V1.md.",
        "The original Form enumeration is historical evidence, not the active total production backlog.",
        ""]
out=ROOT/"docs/MODEL_FIRST_500_10_NIGHTS_V1.md"
out.write_text("\n".join(lines),encoding="utf8")
print("RENDERED_CURRENT_STAGE1_DOC",out,"ROWS",len(tasks))
