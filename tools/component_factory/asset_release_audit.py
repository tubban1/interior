"""Read-only evidence audit for Interior's baseline GLBs and factory runs.

Inspired by Bloomroom's source SHA inventory and release admission gates.
Reports machine fidelity honestly; never grants human approval or publishes GLBs.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
from html import escape
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from workflow import inspect_glb

PRIORITY = (
    "table", "chair", "cabinet", "side_table", "lamp", "tableware",
    "tray", "plant", "vase", "rug", "shelf", "armchair"
)
ID = re.compile(r"^[A-Za-z][A-Za-z0-9_]{1,90}$")
SHA = re.compile(r"^[a-f0-9]{64}$")
MAX_JSON = 3_000_000


def read_json(path: Path) -> dict:
    if not path.is_file() or path.stat().st_size > MAX_JSON:
        raise ValueError("Missing or oversized JSON evidence")
    obj = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(obj, dict):
        raise ValueError("Expected an object")
    return obj


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def _source_path(artifact_root: Path, asset: dict) -> Path:
    """The old task22 manifest has a flat path; actual files are nested by ID.

    Match only a strictly-validated ID under a fixed trusted root and never use
    the untrusted manifest path to perform arbitrary reads.
    """
    aid = asset.get("id")
    if not isinstance(aid, str) or ID.fullmatch(aid) is None:
        raise ValueError("Unsafe asset ID")
    root = artifact_root.resolve()
    candidate = root / aid / (aid + ".glb")
    if not candidate.is_file() or not candidate.resolve().is_relative_to(root):
        raise ValueError("Expected generated GLB absent")
    return candidate


def scan_baseline(manifest: Path, artifact_root: Path) -> list[dict]:
    data = read_json(manifest)
    assets = data.get("assets")
    if not isinstance(assets, list):
        raise ValueError("Missing asset list")
    seen = set()
    rows = []
    for asset in assets:
        aid = asset.get("id")
        row = {
            "source": "task22_baseline",
            "id": aid,
            "family": asset.get("family", "?"),
            "form": asset.get("form", "?"),
            "expected_sha256": asset.get("glb_sha256"),
            "review_status": "not_reviewed",
            "published": bool(asset.get("public_url") and asset.get("reviewed") is True),
        }
        errors = []
        if not isinstance(aid, str) or aid in seen:
            errors.append("duplicate_or_invalid_id")
        else:
            seen.add(aid)
        if not isinstance(asset.get("glb_sha256"), str) or SHA.fullmatch(asset["glb_sha256"]) is None:
            errors.append("invalid_manifest_sha")
        if not errors:
            try:
                glb = _source_path(artifact_root, asset)
                row["local_glb"] = str(glb)
                row["bytes"] = glb.stat().st_size
                if asset.get("size_bytes") != row["bytes"]:
                    errors.append("size_mismatch")
                if file_sha(glb) != asset["glb_sha256"]:
                    errors.append("sha_mismatch")
                if not errors:
                    parsed = inspect_glb(glb)
                    row["mesh_count"] = parsed["mesh_count"]
                    row["materials"] = parsed["material_count"]
            except (OSError, ValueError, RuntimeError) as exc:
                errors.append("glb_fidelity:" + str(exc)[:170])
        row["machine_status"] = "pass" if not errors else "failed"
        row["issues"] = errors
        rows.append(row)
    return rows


def scan_runs(runs_root: Path) -> list[dict]:
    rows = []
    if not runs_root.is_dir():
        return rows
    for folder in sorted(x for x in runs_root.iterdir() if x.is_dir()):
        if not (folder / "build.json").is_file():
            continue
        row = {
            "source": "factory_run", "id": folder.name, "run": folder.name,
            "review_status": "not_reviewed", "published": False,
        }
        errors = []
        try:
            build = read_json(folder / "build.json")
            audit = read_json(folder / "inspection.json")
            imp = read_json(folder / "import_check.json")
            row["family"] = audit.get("family")
            row["form"] = audit.get("form")
            row["expected_sha256"] = audit.get("file_sha256")
            row["source_commit"] = build.get("source_commit")
            if build.get("status") != "built" or audit.get("ok") is not True:
                errors.append("invalid_build_or_inspection")
            glbs = list(folder.glob("items/*/item.glb"))
            if len(glbs) != 1:
                raise ValueError("Expected exactly one GLB")
            glb = glbs[0]
            row["local_glb"] = str(glb)
            row["bytes"] = glb.stat().st_size
            sha = file_sha(glb)
            if sha != audit.get("file_sha256") or sha != imp.get("sha256") or imp.get("ok") is not True:
                errors.append("reimport_sha_or_status_mismatch")
            if not errors:
                parsed = inspect_glb(glb)
                row["mesh_count"] = parsed["mesh_count"]
                row["materials"] = parsed["material_count"]
                fidelity = imp.get("material_fidelity")
                if not isinstance(fidelity, dict) or fidelity.get("ok") is not True:
                    errors.append("material_fidelity_missing_or_failed")
            preview = next(iter(folder.glob("items/*/preview.png")), None)
            if preview:
                row["preview"] = str(preview)
            review_path = folder / "review.json"
            if review_path.is_file():
                review = read_json(review_path)
                if (review.get("approved") is True
                    and review.get("source_glb_sha256") == sha
                    and str(review.get("reviewer", "")).startswith("human:")):
                    row["review_status"] = "human_receipt_present_unverified"
                else:
                    errors.append("invalid_review_receipt")
        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            errors.append("run_fidelity:" + str(exc)[:170])
        row["machine_status"] = "pass" if not errors else "failed"
        row["issues"] = errors
        rows.append(row)
    return rows


def summary(rows: list[dict]) -> dict:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": len(rows),
        "sources": dict(Counter(row["source"] for row in rows)),
        "machine_statuses": dict(Counter(row["machine_status"] for row in rows)),
        "top_failure_reasons": Counter(
            issue.split(":")[0] for row in rows for issue in row["issues"]
        ).most_common(10),
        "review_statuses": dict(Counter(row["review_status"] for row in rows)),
        "published": sum(row["published"] for row in rows),
        "rules": {
            "machine_pass_is_not_human_approval": True,
            "no_automatic_publication": True,
            "model_visible_capability_separate_from_GLBS": True,
        },
    }


def create_gallery(rows: list[dict], output: Path, catalog_previews: Path | None):
    output.parent.mkdir(parents=True, exist_ok=True)
    thumbnails = output.parent / (output.stem + "_previews")
    thumbnails.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image
    except ImportError:
        Image = None
    cards = []
    thumbnail_cache = {}
    def priority(row):
        family = row.get("family")
        return (PRIORITY.index(family) if family in PRIORITY else len(PRIORITY),
                str(family), row["id"])
    for index, row in enumerate(sorted(rows, key=priority)):
        src = Path(row["preview"]) if row.get("preview") else None
        if not src or not src.is_file():
            if catalog_previews:
                candidate = catalog_previews / (str(row.get("family")) + ".png")
                src = candidate if candidate.is_file() else None
        image_html = ""
        if src and src.is_file() and Image is not None:
            try:
                cache_key = str(src.resolve())
                if cache_key not in thumbnail_cache:
                    dest = thumbnails / f"thumb-{len(thumbnail_cache):03d}.jpg"
                    with Image.open(src) as im:
                        im.thumbnail((430, 280))
                        im.convert("RGB").save(dest, "JPEG", quality=76, optimize=True)
                    thumbnail_cache[cache_key] = dest.name
                image_html = f'<img loading="lazy" src="{escape(thumbnails.name + "/" + thumbnail_cache[cache_key])}" alt="Candidate preview or category overview; not human QA">'
            except (OSError, ValueError):
                image_html = ""
        issue = "; ".join(row.get("issues", [])) or "Machine-check passed; visual QA pending"
        tag = "PASS" if row["machine_status"] == "pass" else "FAIL"
        cards.append(
            f'<article class="card"><div class="thumb">{image_html}</div>'
            f'<div class="body"><strong>{escape(str(row["id"]))}</strong>'
            f'<span class="tag {tag.lower()}">{tag}</span>'
            f'<p>{escape(str(row.get("family")))} / {escape(str(row.get("form")))}</p>'
            f'<p class="detail">{escape(issue)}</p>'
            f'<small>SHA: {escape(str(row.get("expected_sha256",""))[:16])} · '
            f'{escape(str(row.get("source","")))} · {escape(str(row.get("review_status","")))}</small></div></article>'
        )
    report = summary(rows)
    html_text = (
        '<!DOCTYPE html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Interior · Candidate GLB verification</title>'
        '<style>body{font:15px system-ui;margin:30px auto;max-width:1500px;padding:0 20px;color:#28372e;background:#f3f5f2}'
        'h1{font-size:28px}p{line-height:1.5}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:17px}'
        '.card{background:white;border:1px solid #d3dad4;border-radius:11px;overflow:hidden}'
        '.thumb{height:210px;background:#e2e4df;display:flex;align-items:center;justify-content:center}'
        '.thumb img{max-width:100%;max-height:100%;object-fit:contain}'
        '.body{padding:14px}.body p{margin:6px 0}.detail{font-size:13px;color:#666;overflow-wrap:anywhere}'
        '.tag{float:right;padding:3px 6px;border-radius:5px;font-size:11px}'
        '.pass{background:#e3f3df;color:#2b662a}.fail{background:#f8e3df;color:#8c3026}'
        'small{color:#66756c}strong{overflow-wrap:anywhere}</style>'
        '<h1>Interior model evidence — not publication approval</h1>'
        '<p>Local, read-only. Catalog thumbnails illustrate a family; they are NOT proof that an individual GLB renders correctly. '
        'Human 3D Viewer review and signed admission receipts are still required.</p>'
        f'<p><b>GLBs:</b> {report["total"]} · <b>machine pass:</b> {report["machine_statuses"].get("pass",0)} · '
        f'<b>failed:</b> {report["machine_statuses"].get("failed",0)} · <b>published:</b> {report["published"]}</p>'
        '<div class="grid">' + "".join(cards) + "</div></html>"
    )
    output.write_text(html_text, encoding="utf8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--artifacts", type=Path, required=True)
    ap.add_argument("--runs", type=Path)
    ap.add_argument("--catalog-previews", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--html", type=Path)
    ns = ap.parse_args(argv)
    rows = scan_baseline(ns.manifest, ns.artifacts)
    if ns.runs:
        rows.extend(scan_runs(ns.runs))
    ns.out.parent.mkdir(parents=True, exist_ok=True)
    result = {"summary": summary(rows), "assets": rows}
    ns.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    if ns.html:
        create_gallery(rows, ns.html, ns.catalog_previews)
    print(json.dumps(result["summary"], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
