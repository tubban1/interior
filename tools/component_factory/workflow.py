#!/usr/bin/env python3
"""Cross-agent offline Windows Blender Component Factory.

Build -> inspect/reimport -> human review -> local immutable library.
Never uploads assets or changes the cloud manifest, Vercel or live MCP.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
from typing import Any

if __package__:
    from .visual_review_contract import validate_review, VisualReviewError
else:
    from visual_review_contract import validate_review, VisualReviewError

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "component_factory"
RUNS = OUT / "runs"
LIBRARY = Path(os.environ.get("INTERIOR_ASSET_LIBRARY_DIR") or (ROOT.parent / "interior-asset-library" if os.name == "nt" else OUT / "library"))
SAFE = re.compile(r"^[a-z][a-z0-9_]{0,80}$")
FORM = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]{0,80}$")
RUN = re.compile(r"^[a-z0-9][a-z0-9_-]{0,60}$")
VERSION = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
CHUNK_JSON = 0x4E4F534A
QA_CHECKS = ("geometry", "dimensions", "materials", "visual", "studio", "rights")


class FactoryError(RuntimeError):
    pass


def require(ok: bool, message: str) -> None:
    if not ok:
        raise FactoryError(message)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with temp.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, sort_keys=True, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(temp, path)


def read_json(path: Path) -> dict[str, Any]:
    require(path.is_file(), f"Missing file: {path}")
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(value, dict), f"Expected JSON object: {path}")
    return value


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def checked_run(run_id: str) -> Path:
    require(bool(RUN.fullmatch(run_id)), "Run ID must be safe lowercase ASCII (1-61 chars)")
    return RUNS / run_id


@contextmanager
def file_lock(name: str):
    """Nonblocking, cross-process shared lock. Blender lock matches legacy MCP."""
    if name == ".interior_asset_library.lock":
        path = LIBRARY / ".library.lock"
    elif name == ".interior_blender.lock" and os.environ.get("INTERIOR_BLENDER_LOCK_PATH"):
        path = Path(os.environ["INTERIOR_BLENDER_LOCK_PATH"]).expanduser().resolve()
    elif name == ".interior_blender.lock" and os.name == "nt" and (ROOT.parent / "interior" / "mcp").is_dir():
        # Share the original live Interior MCP Blender lock across all sibling worktrees.
        path = ROOT.parent / "interior" / "output" / name
    else:
        path = ROOT / "output" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = open(path, "a+b")
    locked = False
    try:
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            try:
                initial_byte = stream.read(1)
            except PermissionError as e:
                raise FactoryError(
                    "BLENDER_OR_LIBRARY_BUSY: shared Windows lock byte is held by another process"
                ) from e
            if initial_byte == b"":
                stream.seek(0)
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                locked = True
            except OSError as e:
                raise FactoryError("BLENDER_OR_LIBRARY_BUSY: another Interior task holds the lock") from e
        else:
            import fcntl
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
            except BlockingIOError as e:
                raise FactoryError("BLENDER_OR_LIBRARY_BUSY: another Interior task holds the lock") from e
        yield
    finally:
        if locked:
            if os.name == "nt":
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        stream.close()


def inspect_glb(path: Path) -> dict:
    require(path.is_file() and path.stat().st_size >= 32, "Missing/truncated GLB")
    length = path.stat().st_size
    require(length <= 500_000_000, "Model exceeds 500 MB size policy")
    with path.open("rb") as file:
        header = file.read(12)
        magic, version, declared = struct.unpack("<4sII", header)
        require(magic == b"glTF" and version == 2 and declared == length, "Invalid GLB 2.0 header/length")
        chunk_header = file.read(8)
        require(len(chunk_header) == 8, "Missing JSON chunk")
        json_length, json_type = struct.unpack("<II", chunk_header)
        require(json_type == CHUNK_JSON and 0 < json_length <= 20_000_000, "Invalid GLB JSON chunk")
        data = file.read(json_length)
        require(len(data) == json_length, "Truncated GLB JSON chunk")
        gltf = json.loads(data.decode("utf-8").strip(" \t\r\n\x00"))
    require(isinstance(gltf, dict) and gltf.get("asset", {}).get("version") == "2.0", "Invalid glTF metadata")
    require(len(gltf.get("meshes", [])) > 0, "GLB has no meshes")
    require(len(gltf.get("nodes", [])) > 0 and len(gltf.get("scenes", [])) > 0, "GLB has no scene")
    for entry in gltf["meshes"]:
        require(bool(entry.get("primitives")), "GLB mesh has no primitives")
    materials = gltf.get("materials", [])
    # P0 gate (2026-11-11): procedural colours used to vanish on export, importing white.
    # A non-transmissive material must carry an explicit baseColorFactor or baseColorTexture.
    colourless = [m.get("name", "?") for m in materials
                  if not {"baseColorFactor", "baseColorTexture"} & set(m.get("pbrMetallicRoughness", {}))
                  and "KHR_materials_transmission" not in m.get("extensions", {})]
    require(not colourless, "GLB materials lost base colour on export: " + ", ".join(colourless))
    textured = any("baseColorTexture" in m.get("pbrMetallicRoughness", {}) or "normalTexture" in m for m in materials)
    has_uv = all("TEXCOORD_0" in p.get("attributes", {}) for me in gltf["meshes"] for p in me["primitives"])
    require(not textured or has_uv, "GLB uses textures but some primitives have no TEXCOORD_0")
    require(all("uri" not in im for im in gltf.get("images", [])), "GLB must be self-contained (no external image URIs)")
    return {
        "valid": True, "sha256": sha(path), "bytes": length, "mesh_count": len(gltf["meshes"]),
        "node_count": len(gltf["nodes"]), "material_count": len(materials),
        "image_count": len(gltf.get("images", [])), "texture_count": len(gltf.get("textures", [])),
        "all_primitives_have_texcoord_0": has_uv,
        "extensions_used": sorted(gltf.get("extensionsUsed", [])),
    }


def bbox_cm(record: dict) -> dict:
    box = record.get("bbox_cm")
    require(isinstance(box, dict) and isinstance(box.get("size"), list) and len(box["size"]) == 3, "Missing generated bbox")
    dims = box["size"]
    require(all(type(x) in (int, float) and 0 < x <= 100000 for x in dims), "Nonpositive/nonfinite dimensions")
    return dict(zip(("width", "depth", "height"), dims))


def locate(run_id: str) -> tuple[Path, Path, Path]:
    folder = checked_run(run_id)
    require((folder / "build.json").is_file(), "Run does not exist or was never started")
    candidates = [p for p in (folder / "items").glob("*/item.glb") if p.is_file()]
    require(len(candidates) == 1, f"Expected exactly one generated GLB, found {len(candidates)}")
    glb = candidates[0]
    item_json = glb.parent / "item.json"
    require(item_json.is_file() and (glb.parent / "preview.png").is_file(), "Missing item.json or preview.png")
    return folder, glb, item_json


def inspect_run(run_id: str, *, require_import: bool = True) -> dict:
    folder, glb, item_json = locate(run_id)
    record = read_json(item_json)
    built = read_json(folder / "build.json")
    require(built.get("status") == "built", "Build is not marked successful")
    require(record.get("family") == built["request"]["family"] and record.get("form") == built["request"]["form"], "Generated item identity mismatch")
    geometry = inspect_glb(glb)
    dimensions = bbox_cm(record)
    if require_import:
        check = read_json(folder / "import_check.json")
        require(check.get("ok") is True and check.get("sha256") == geometry["sha256"],
                "Blender GLB re-import evidence is missing/stale/failed")
        # task23 P0: re-import must prove material fidelity, not only that the file parses.
        fidelity = check.get("material_fidelity")
        require(isinstance(fidelity, dict) and fidelity.get("ok") is True,
                "Blender re-import material/UV fidelity evidence missing or failed")
    output = {
        "ok": True, "run_id": run_id, "source_commit": built.get("source_commit"),
        "family": record["family"], "form": record["form"],
        "params": record.get("actual_params", {}), "bbox_cm": dimensions,
        "file": str(glb), "preview": str(glb.parent / "preview.png"),
        "file_sha256": geometry["sha256"], "geometry": geometry,
        "blender_reimport": require_import,
    }
    save_json(folder / "inspection.json", output)
    return output


def resolve_blender(override: str | None) -> Path:
    selected = override or os.environ.get("INTERIOR_BLENDER")
    if not selected and os.name == "nt":
        selected = r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
    require(bool(selected), "Windows Blender path required via --blender or INTERIOR_BLENDER")
    path = Path(selected).resolve()
    require(path.is_file(), f"Blender executable not found: {path}")
    return path


def source_sha() -> str | None:
    result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def run_blender(blender: Path, script: Path, args: list[str], logfile: Path, timeout_seconds: int = 240) -> None:
    cmd = [str(blender), "-b", "-t", "1", "--python", str(script), "--", *args]
    with file_lock(".interior_blender.lock"):
        with logfile.open("a", encoding="utf-8", errors="replace") as log:
            log.write("\n== " + now() + " blender " + script.name + " ==\n")
            log.flush()
            try:
                result = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                        stdin=subprocess.DEVNULL, timeout=timeout_seconds)
            except subprocess.TimeoutExpired as e:
                raise FactoryError(f"Blender exceeded {timeout_seconds}s; inspect build.log before retry") from e
            require(result.returncode == 0, f"Blender {script.name} failed ({result.returncode}); inspect {logfile}")


def build(args: argparse.Namespace) -> dict:
    require(bool(RUN.fullmatch(args.run)), "Invalid --run value")
    require(bool(SAFE.fullmatch(args.family)) and bool(FORM.fullmatch(args.form)), "Invalid family/form")
    params = json.loads(args.params)
    require(isinstance(params, dict), "Params must be a JSON object")
    blender = resolve_blender(args.blender)
    preset = getattr(args, "material_preset", None)
    require(preset is None or (preset == "string_lights_lit"
            and (args.family, args.form) == ("string_lights", "wall_drape")),
            "string_lights_lit material preset is only valid for string_lights/wall_drape")
    folder = checked_run(args.run)
    require(not folder.exists(), "Run already exists: refusing to overwrite a previous build")
    folder.mkdir(parents=True)
    request = {"family": args.family, "form": args.form, "params": params}
    if preset is not None:
        request["material_preset"] = preset
    save_json(folder / "request.json", request)
    state = {"status": "started", "run_id": args.run, "request": request,
             "blender": str(blender), "source_commit": source_sha(), "started_at": now()}
    save_json(folder / "build.json", state)
    try:
        run_blender(blender, ROOT / "tools" / "item_cli.py",
                    ["--request-file", str(folder / "request.json"), "--dest", str(folder / "items")],
                    folder / "build.log", args.timeout_seconds)
        state.update(status="built", completed_at=now())
        save_json(folder / "build.json", state)
        _folder, glb, _metadata = locate(args.run)
        run_blender(blender, ROOT / "tools" / "component_factory" / "reimport_item.py",
                    ["--glb", str(glb), "--result", str(folder / "import_check.json"),
                     "--expect", str(_metadata)],
                    folder / "build.log", args.timeout_seconds)
        result = inspect_run(args.run)
        return {"ok": True, "status": "candidate_verified", **result}
    except Exception as exc:
        state.update(status="failed", failed_at=now(), error=str(exc))
        save_json(folder / "build.json", state)
        raise


def _forbid_replacing_approved_candidate(run_id: str, folder: Path, family: str, form: str) -> None:
    """A mutable work slot must never destroy a signed Ready/staged source."""
    catalog_path = LIBRARY / "catalog.v1.json"
    if catalog_path.is_file():
        catalog = read_json(catalog_path)
        for item in catalog.get("assets", []):
            meta = LIBRARY / item["relative_metadata"]
            if meta.is_file() and read_json(meta).get("source_run") == run_id:
                raise FactoryError("This run is staged/approved; use a new version slot")
    review = folder / "review.json"
    if review.is_file() and read_json(review).get("approved") is True:
        raise FactoryError("Reviewed candidate is locked; use a new version slot")
    previous = next((folder / "items").glob("*/item.glb"), None)
    if previous is None:
        return
    previous_sha = sha(previous)
    for packet_file in (ROOT / "output").rglob("*.packet.json"):
        packet = read_json(packet_file)
        if packet.get("stage") == 3 and packet.get("result") == "ready":
            if any(e.get("role") == "candidate_glb" and e.get("sha256") == previous_sha
                   for e in packet.get("evidence", [])):
                raise FactoryError("This source SHA has a signed Stage-3 Ready packet; cannot overwrite")


def iterate(args: argparse.Namespace) -> dict:
    """One active candidate for a Form/profile, replaced only after successful QA.

    Blender writes to a disposable sibling; the current candidate survives a
    failed build, reimport or process interruption. No growing attempt folder.
    """
    require(bool(RUN.fullmatch(args.run)), "Invalid work-slot run ID")
    require(bool(SAFE.fullmatch(args.family)) and bool(FORM.fullmatch(args.form)),
            "Invalid family/form")
    folder = checked_run(args.run)
    short = hashlib.sha256(args.run.encode("utf-8")).hexdigest()[:20]
    scratch = RUNS / ("incoming-" + short)
    backup = RUNS / ("previous-" + short)
    with file_lock(".interior_work_slot_" + short + ".lock"):
        # Restore from a crash between the two directory renames.
        if backup.exists() and not folder.exists():
            os.replace(backup, folder)
        if backup.exists():
            require(folder.exists(), "Missing current slot during interrupted rotation")
            try:
                inspect_run(args.run)
            except Exception:
                # A crash left an invalid promoted slot. Restore the old verified source.
                require((backup / "build.json").is_file(), "Old rollback has no build evidence")
                shutil.rmtree(folder)
                os.replace(backup, folder)
                inspect_run(args.run)
            _forbid_replacing_approved_candidate(args.run, folder, args.family, args.form)
            if backup.exists():
                shutil.rmtree(backup)
        if folder.exists():
            old = read_json(folder / "request.json")
            require(old["family"] == args.family and old["form"] == args.form,
                    "Work slot belongs to a different Family/Form")
            require(old.get("material_preset") == getattr(args, "material_preset", None),
                    "Work slot belongs to a different material preset")
            _forbid_replacing_approved_candidate(args.run, folder, args.family, args.form)
        # Any old incoming dir is expendable: it was never promoted to active.
        if scratch.exists():
            shutil.rmtree(scratch)
        temporary = argparse.Namespace(**vars(args))
        temporary.run = scratch.name
        try:
            built = build(temporary)  # Generates + Blender reimports and inspects.
            require(built["status"] == "candidate_verified", "New candidate not verified")
            replaced_existing = folder.exists()
            if replaced_existing:
                os.replace(folder, backup)
            try:
                os.replace(scratch, folder)
            except Exception:
                if backup.exists() and not folder.exists():
                    os.replace(backup, folder)
                raise
            # Verify the promoted folder before deleting the rollback candidate.
            try:
                inspected = inspect_run(args.run)
                record = read_json(folder / "build.json")
                record["run_id"] = args.run
                record["mutable_work_slot"] = True
                save_json(folder / "build.json", record)
            except Exception:
                shutil.rmtree(folder)
                if backup.exists():
                    os.replace(backup, folder)
                raise
            if backup.exists():
                shutil.rmtree(backup)
            last_failure = OUT / "failures" / (args.run + ".json")
            if last_failure.exists():
                last_failure.unlink()
            return {"ok": True, "status": "candidate_verified",
                    "work_slot": args.run, "revisions_retained": 1,
                    "old_candidate_glb_removed": replaced_existing, **inspected}
        except Exception as exc:
            if scratch.exists():
                shutil.rmtree(scratch)
            save_json(OUT / "failures" / (args.run + ".json"),
                      {"run_id": args.run, "family": args.family, "form": args.form,
                       "at": now(), "reason": str(exc), "active_candidate_preserved": folder.exists()})
            raise


def qa_render(args: argparse.Namespace) -> dict:
    """Blender reimport + Cycles overview/close-up of the exact candidate GLB (no shader edits)."""
    folder, glb, _item = locate(args.run)
    blender = resolve_blender(args.blender)
    require(bool(re.fullmatch(r"qa[a-z0-9_]{0,20}", args.out_name)), "--out-name must look like qa or qa_xxx")
    mutable = read_json(folder / "build.json").get("mutable_work_slot") is True
    dest = folder / ("qa" if mutable else args.out_name)
    temp = folder / "qa_incoming"
    # A mutable work slot keeps only its current QA renders, never qa_v1/v2/v3.
    lock_name = ".interior_work_slot_" + hashlib.sha256(args.run.encode("utf-8")).hexdigest()[:20] + ".lock"
    with file_lock(lock_name if mutable else ".interior_blender_qa_report.lock"):
        if mutable:
            request = read_json(folder / "request.json")
            _forbid_replacing_approved_candidate(args.run, folder, request["family"], request["form"])
            if temp.exists():
                shutil.rmtree(temp)
            old = folder / "qa_previous"
            if old.exists():
                if not dest.exists():
                    os.replace(old, dest)
                else:
                    shutil.rmtree(old)
        render_to = temp if mutable else dest
        try:
            run_blender(blender, ROOT / "tools" / "component_factory" / "render_reimport.py",
                        ["--glb", str(glb), "--out", str(render_to), "--samples", str(args.samples)] + (["--reflect"] if args.reflect else []) + sum((["--detail", d] for d in (args.detail or [])), []),
                        folder / "qa_render.log", args.timeout_seconds)
            report = read_json(render_to / "reimport_report.json")
            require(report.get("sha256") == sha(glb), "QA render hash does not match current GLB")
            if mutable:
                old = folder / "qa_previous"
                if old.exists():
                    shutil.rmtree(old)
                if dest.exists():
                    os.replace(dest, old)
                try:
                    os.replace(temp, dest)
                except Exception:
                    if old.exists() and not dest.exists():
                        os.replace(old, dest)
                    raise
                if old.exists():
                    shutil.rmtree(old)
                for other in folder.iterdir():
                    if other.is_dir() and re.fullmatch(r"qa[a-z0-9_]{0,20}", other.name) and other != dest:
                        shutil.rmtree(other)
        finally:
            if mutable and temp.exists():
                shutil.rmtree(temp)
    return {"ok": True, "run_id": args.run, "report": str(dest / "reimport_report.json"),
            "sha256": report["sha256"], "totals": report["totals"],
            "white_untextured_materials": report["white_untextured_materials"],
            "max_bbox_error_cm": report["max_bbox_error_cm"]}


def resolve_evidence(run_folder: Path, value: object) -> str:
    require(isinstance(value, str) and bool(value), "Review evidence paths must be nonempty strings")
    candidate = (run_folder / value).resolve()
    require(candidate.is_relative_to(run_folder.resolve()) and candidate.is_file(), "Missing/unsafe evidence file")
    return value


def stage(args: argparse.Namespace) -> dict:
    folder = checked_run(args.run)
    result = inspect_run(args.run)
    review = read_json(Path(args.review))
    require(isinstance(review.get("reviewer"), str) and review["reviewer"].strip(),
            "Explicit named reviewer required")
    require(review.get("approved") is True, "Reviewer must explicitly approve this version")
    require(review.get("source_glb_sha256") == result["file_sha256"], "Reviewer must approve this exact GLB hash")
    visual_path = (folder / str((review.get("evidence") or {}).get("visual", ""))).resolve()
    visual_hashes = [sha(visual_path)] if visual_path.is_file() and visual_path.is_relative_to(folder.resolve()) else []
    try:
        validate_review(review, result["file_sha256"], visual_hashes)
    except VisualReviewError as exc:
        raise FactoryError(str(exc)) from exc
    qa = review.get("qa")
    require(isinstance(qa, dict) and all(qa.get(name) is True for name in QA_CHECKS),
            "All six QA flags must be explicitly approved")
    rights = review.get("rights")
    require(isinstance(rights, dict) and rights.get("approved") is True
            and rights.get("source") == "self_generated" and
            isinstance(rights.get("license"), str) and rights["license"].strip(), "Rights/license not approved")
    evidence = review.get("evidence")
    require(isinstance(evidence, dict), "Named visual/studio/material evidence required")
    for key in ("visual", "studio", "materials"):
        resolve_evidence(folder, evidence.get(key))
    require(bool(VERSION.fullmatch(args.version)), "Version must be x.y.z")
    ident = f"{result['family']}_{result['form']}".lower()
    require(bool(SAFE.fullmatch(ident)), "Invalid component identity")
    sha256 = result["file_sha256"]
    target_dir = LIBRARY / result["family"] / ident / args.version
    # Never overwrite files or registration, even when agent repeats a request.
    with file_lock(".interior_asset_library.lock"):
        require(not target_dir.exists(), "Version already staged; choose a new semantic version")
        target_dir.mkdir(parents=True)
        source = Path(result["file"])
        target = target_dir / (sha256 + ".glb")
        shutil.copyfile(source, target)
        require(sha(target) == sha256, "Copied asset hash mismatch")
        metadata = {
            "status": "local_approved_not_cloud_published",
            "id": ident, "family": result["family"], "form": result["form"],
            "version": args.version, "glb_sha256": sha256, "bbox_cm": result["bbox_cm"],
            "material_slots": review.get("material_slots", []), "qa": qa, "rights": rights,
            "reviewer": review["reviewer"], "reviewed_at": now(),
            "source_run": args.run, "source_commit": result["source_commit"],
            "object_key_proposal": f"components/{result['family']}/{ident}/{args.version}/{sha256}.glb",
            "evidence": evidence, "cloud_verified": False,
        }
        # Preserve reviewer evidence in the shared library, not just ephemeral worktree output.
        copied = {}
        evidence_dir = target_dir / "evidence"
        evidence_dir.mkdir()
        for key in ("visual", "studio", "materials"):
            evidence_file = (folder / evidence[key]).resolve()
            evidence_name = key + "_" + evidence_file.name
            shutil.copyfile(evidence_file, evidence_dir / evidence_name)
            copied[key] = "evidence/" + evidence_name
        shutil.copyfile(folder / "inspection.json", target_dir / "inspection.json")
        shutil.copyfile(folder / "import_check.json", target_dir / "import_check.json")
        shutil.copyfile(next((folder / "items").glob("*/item.json")), target_dir / "item.json")
        shutil.copyfile(Path(args.review), target_dir / "review.json")
        metadata["evidence"] = copied
        save_json(target_dir / "metadata.json", metadata)
        # Local-only searchable index, never considered a cloud publication marker.
        catalog_path = LIBRARY / "catalog.v1.json"
        catalog = read_json(catalog_path) if catalog_path.is_file() else {
            "schema_version": "1.0", "state": "local_approved_not_cloud_published", "assets": []}
        require(catalog.get("schema_version") == "1.0" and isinstance(catalog.get("assets"), list),
                "Invalid local asset catalog")
        require(not any(x.get("id") == ident and x.get("version") == args.version
                        for x in catalog["assets"]), "Local catalog already contains this version")
        catalog["assets"].append({"id": ident, "family": result["family"],
                                  "version": args.version, "glb_sha256": sha256,
                                  "relative_metadata": str((target_dir / "metadata.json").relative_to(LIBRARY)).replace(chr(92), "/")})
        catalog["assets"].sort(key=lambda x: (x["id"], x["version"]))
        save_json(catalog_path, catalog)
        return {"ok": True, "status": metadata["status"], "folder": str(target_dir),
                "catalog": str(catalog_path), "sha256": sha256,
                "next": "upload to object storage, verify remote bytes and Studio before public manifest PR"}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="Generate and Blender-reimport one item into local candidate output")
    b.add_argument("--run", required=True)
    b.add_argument("--one-shot", action="store_true",
                   help="Isolated regression fixture only; production must reuse one working slot")
    b.add_argument("--family", required=True)
    b.add_argument("--form", required=True)
    b.add_argument("--params", default="{}")
    b.add_argument("--material-preset", choices=["string_lights_lit"])
    b.add_argument("--blender", default=None)
    b.add_argument("--timeout-seconds", type=int, default=240,
                   help="Per Blender subtask timeout; default 240s, max 14400s")
    v = sub.add_parser("verify", help="Reinspect existing candidate and reimport evidence")
    v.add_argument("--run", required=True)
    q = sub.add_parser("qa-render", help="Reimport GLB in Blender, record materials/topology, Cycles renders")
    q.add_argument("--run", required=True)
    q.add_argument("--blender", default=None)
    q.add_argument("--samples", type=int, default=24)
    q.add_argument("--timeout-seconds", type=int, default=900)
    q.add_argument("--out-name", default="qa", help="Legacy one-shot evidence folder; mutable slots keep only qa/")
    q.add_argument("--reflect", action="store_true", help="Off-camera coloured reflection targets (mirror/glass/metal)")
    q.add_argument("--detail", action="append", help="Extra 30 cm detail shot of parts whose mesh name contains this text; optional @x,y,z view direction (repeatable)")
    s = sub.add_parser("stage", help="Manual QA approval into immutable local model library; NO cloud release")
    s.add_argument("--run", required=True)
    s.add_argument("--version", required=True)
    s.add_argument("--review", required=True)
    ns = p.parse_args(argv)
    try:
        if ns.command == "build" and not (60 <= ns.timeout_seconds <= 14400):
            raise FactoryError("Blender timeout must be between 60 and 14400 seconds")
        result = (build(ns) if ns.one_shot else iterate(ns)) if ns.command == "build" else (
            inspect_run(ns.run) if ns.command == "verify" else
            qa_render(ns) if ns.command == "qa-render" else stage(ns))
        print(json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2))
        return 0
    except (FactoryError, OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
