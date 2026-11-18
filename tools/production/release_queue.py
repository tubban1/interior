"""Owner-approved release queue for the Interior Blob release workflow.

The operator (Windows) packs reviewed Stage-3 Ready folders into one
deterministic bundle and writes a small queue manifest. The manifest -- never
the binaries -- goes into Git through a pull request; the owner merging that
PR is the per-batch approval. The GitHub workflow then:

  verify  (no secrets): bundle SHA == manifest, safe extraction, per-item
          GLB/packet/rights SHA, signed Stage-3 Ready, rights, source commit
          already on main, limits.
  upload  (Blob secret, main only): reconcile-or-upload each item with
          overwrite disabled through stage_blob, verify remote HTTPS bytes and
          write immutable staging receipts. Staging is NOT publication.

Commands:
  make    --pack DIR... --tag TAG --out-bundle ZIP --out-queue JSON
  verify  --queue JSON --bundle ZIP --work DIR [--main-ref REF]
  upload  --queue JSON --work DIR --receipts DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import time
import zipfile
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/production"), str(ROOT / "tools/component_factory")]

SCHEMA = "interior.release-queue.v1"
MAX_ITEMS = 40
MAX_MEMBER_BYTES = 64 * 1024 * 1024
MAX_TOTAL_BYTES = 400 * 1024 * 1024
MAX_MEMBERS = 40 * 40
SAFE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{1,80}$")
VER = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
SHA = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")
TAG = re.compile(r"^release-queue-[0-9]{8}-[a-z0-9-]{1,40}$")
QUEUE_ID = re.compile(r"^[0-9]{8}-[a-z0-9-]{1,40}$")
MEMBER_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,96}\.(json|png|glb)$")
REQUIRED = ("asset.glb", "stage3.packet.json", "rights_verified.json")
FIXED_TIME = (2020, 1, 1, 0, 0, 0)


class QueueRejected(ValueError):
    pass


def demand(ok, message):
    if not ok:
        raise QueueRejected(message)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def canonical(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def split_key(task_id: str):
    m = re.fullmatch(r"family:([A-Za-z0-9_]+)/form:([A-Za-z0-9_]+)", task_id or "")
    demand(m is not None, "Packet task ID is not family:<f>/form:<f>")
    return m.group(1), m.group(2)


# ----------------------------------------------------------------- make (operator)

def make(packs, *, tag, out_bundle, out_queue, version="1.0.0", stage_fn=None):
    demand(TAG.fullmatch(tag or ""), "Release tag must be release-queue-YYYYMMDD-<slug>")
    demand(VER.fullmatch(version), "Semantic version required")
    demand(1 <= len(packs) <= MAX_ITEMS, f"1..{MAX_ITEMS} packs per queue")
    items, members = [], []
    for pack in sorted(Path(p).resolve() for p in packs):
        for name in REQUIRED:
            demand((pack / name).is_file(), f"{pack.name}: missing {name}")
        packet = json.loads((pack / "stage3.packet.json").read_text(encoding="utf-8-sig"))
        demand(packet.get("stage") == 3 and packet.get("result") == "ready",
               f"{pack.name}: not a Stage-3 Ready packet")
        family, form = split_key(packet.get("task_id"))
        folder = f"{family}__{form}"
        files = sorted(p for p in pack.iterdir() if p.is_file())
        for f in files:
            demand(MEMBER_NAME.fullmatch(f.name) and not f.is_symlink(), f"{folder}: unexpected file {f.name}")
            members.append((f"{folder}/{f.name}", f))
        glb = pack / "asset.glb"
        items.append({
            "family": family, "form": form, "version": version, "folder": folder,
            "glb_sha256": sha_file(glb), "glb_bytes": glb.stat().st_size,
            "packet_sha256": sha_file(pack / "stage3.packet.json"),
            "rights_sha256": sha_file(pack / "rights_verified.json"),
            "source_commit": packet.get("source_commit"),
        })
    if stage_fn is None:
        from stage_blob import stage as stage_fn  # noqa: PLC0415
    for it in items:  # real signed-packet/rights checks at pack time, so CI never sees an unpackable folder
        d = next(p for p in sorted(Path(x).resolve() for x in packs) if sha_file(p / "asset.glb") == it["glb_sha256"])
        stage_fn(d / "stage3.packet.json", d / "asset.glb", family=it["family"], form=it["form"],
                 version=version, rights_path=d / "rights_verified.json", out=d / "_unused", dry_run=True)
        demand(not any(p.is_dir() for p in d.iterdir()), f"{it['folder']}: evidence subfolders are not bundled")
    keys = [(i["family"], i["form"]) for i in items]
    demand(len(set(keys)) == len(keys), "Duplicate Family/Form in queue")
    out_bundle = Path(out_bundle)
    demand(not out_bundle.exists(), "Bundle already exists; queues are immutable")
    with zipfile.ZipFile(out_bundle, "w", zipfile.ZIP_STORED) as z:
        for arc, src in members:
            info = zipfile.ZipInfo(arc, FIXED_TIME)
            info.external_attr = 0o644 << 16
            z.writestr(info, src.read_bytes())
    queue_id = tag[len("release-queue-"):]
    queue = {
        "schema_version": SCHEMA, "queue_id": queue_id, "release_tag": tag,
        "bundle_asset": out_bundle.name, "bundle_sha256": sha_file(out_bundle),
        "bundle_bytes": out_bundle.stat().st_size, "count": len(items), "items": items,
        "state": "awaiting_owner_merge_not_uploaded_not_published",
    }
    validate_queue(queue)
    out_queue = Path(out_queue)
    demand(not out_queue.exists(), "Queue manifest already exists; queues are immutable")
    out_queue.parent.mkdir(parents=True, exist_ok=True)
    out_queue.write_bytes(canonical(queue))
    return {"queue": str(out_queue), "queue_sha256": sha_file(out_queue),
            "bundle": str(out_bundle), "bundle_sha256": queue["bundle_sha256"], "count": len(items)}


# ----------------------------------------------------------------- verify (CI, no secrets)

def validate_queue(q):
    demand(isinstance(q, dict) and q.get("schema_version") == SCHEMA, "Wrong queue schema")
    demand(QUEUE_ID.fullmatch(q.get("queue_id") or ""), "Invalid queue ID")
    demand(q.get("release_tag") == "release-queue-" + q["queue_id"], "Tag must bind queue ID")
    demand(isinstance(q.get("bundle_asset"), str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,96}\.zip", q["bundle_asset"]),
           "Invalid bundle asset name")
    demand(SHA.fullmatch(q.get("bundle_sha256") or ""), "Bundle SHA required")
    demand(isinstance(q.get("bundle_bytes"), int) and 0 < q["bundle_bytes"] <= MAX_TOTAL_BYTES, "Bundle size out of range")
    items = q.get("items")
    demand(isinstance(items, list) and 1 <= len(items) <= MAX_ITEMS and q.get("count") == len(items),
           "Item count out of range or mismatched")
    seen = set()
    for it in items:
        demand(SAFE.fullmatch(it.get("family") or "") and SAFE.fullmatch(it.get("form") or ""), "Unsafe Family/Form")
        demand(VER.fullmatch(it.get("version") or ""), "Invalid version")
        demand(it.get("folder") == f"{it['family']}__{it['form']}", "Folder must derive from Family/Form")
        for k in ("glb_sha256", "packet_sha256", "rights_sha256"):
            demand(SHA.fullmatch(it.get(k) or ""), f"{k} required")
        demand(COMMIT.fullmatch(it.get("source_commit") or ""), "Full source commit required")
        demand(isinstance(it.get("glb_bytes"), int) and 0 < it["glb_bytes"] <= MAX_MEMBER_BYTES, "GLB size out of range")
        key = (it["family"], it["form"])
        demand(key not in seen, "Duplicate Family/Form in queue")
        seen.add(key)
    return q


def safe_extract(bundle, work, q):
    work = Path(work).resolve()
    demand(not work.exists() or not any(work.iterdir()), "Work directory must be empty")
    work.mkdir(parents=True, exist_ok=True)
    folders = {it["folder"] for it in q["items"]}
    total = 0
    with zipfile.ZipFile(bundle) as z:
        infos = z.infolist()
        demand(len(infos) <= MAX_MEMBERS, "Too many bundle members")
        names = set()
        for info in infos:
            p = PurePosixPath(info.filename)
            demand(not info.is_dir() and len(p.parts) == 2 and not info.filename.startswith("/")
                   and "\\" not in info.filename and p.parts[0] in folders
                   and MEMBER_NAME.fullmatch(p.parts[1]), f"Unsafe bundle member {info.filename!r}")
            demand(info.filename not in names, "Duplicate bundle member")
            names.add(info.filename)
            demand((info.external_attr >> 16) & 0o170000 in (0, 0o100000), "Non-regular bundle member")
            demand(info.compress_type == zipfile.ZIP_STORED, "Bundle members must be stored, not compressed")
            demand(0 <= info.file_size <= MAX_MEMBER_BYTES, "Bundle member too large")
            total += info.file_size
            demand(total <= MAX_TOTAL_BYTES, "Bundle too large")
        for info in infos:
            dest = (work / info.filename).resolve()
            demand(work in dest.parents, "Path escapes work directory")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, dest.open("wb") as out:
                remaining = info.file_size
                while True:
                    block = src.read(1 << 20)
                    if not block:
                        break
                    remaining -= len(block)
                    demand(remaining >= 0, "Bundle member exceeds declared size")
                    out.write(block)
    return work


def is_on_main(commit, main_ref):
    r = subprocess.run(["git", "merge-base", "--is-ancestor", commit, main_ref], cwd=ROOT,
                       capture_output=True, text=True)
    return r.returncode == 0


def load_bound_queue(queue_path):
    """Validate a queue and bind its ID to its file name; refuse revoked or consumed queues."""
    queue_path = Path(queue_path)
    raw = queue_path.read_bytes()
    q = validate_queue(json.loads(raw.decode("utf-8")))
    demand(q["queue_id"] == queue_path.stem, "Queue ID must equal the manifest file name")
    revoked_path = queue_path.parent / "revoked.json"
    if revoked_path.is_file():
        rev = json.loads(revoked_path.read_text(encoding="utf-8"))
        demand(q["queue_id"] not in rev.get("queue_ids", []), "Queue has been revoked")
        bad = set(rev.get("glb_sha256", []))
        demand(not any(it["glb_sha256"] in bad for it in q["items"]), "Queue contains a revoked GLB")
    demand(not (queue_path.parent / "receipts" / f"{q['queue_id']}.json").exists(),
           "Queue already consumed (receipt recorded on main); create a new queue instead")
    return q, raw


def verify(queue_path, bundle, work, *, main_ref="origin/main", stage_fn=None, on_main=None):
    q, raw = load_bound_queue(queue_path)
    demand(sha_file(bundle) == q["bundle_sha256"] and Path(bundle).stat().st_size == q["bundle_bytes"],
           "Bundle bytes differ from the owner-approved queue")
    work = safe_extract(bundle, work, q)
    if stage_fn is None:
        from stage_blob import stage as stage_fn  # noqa: PLC0415
    on_main = on_main or (lambda c: is_on_main(c, main_ref))
    checked = []
    for it in q["items"]:
        d = work / it["folder"]
        glb, packet, rights = d / "asset.glb", d / "stage3.packet.json", d / "rights_verified.json"
        for f in (glb, packet, rights):
            demand(f.is_file(), f"{it['folder']}: missing {f.name}")
        demand(sha_file(glb) == it["glb_sha256"] and glb.stat().st_size == it["glb_bytes"], f"{it['folder']}: GLB differs")
        demand(sha_file(packet) == it["packet_sha256"], f"{it['folder']}: packet differs")
        demand(sha_file(rights) == it["rights_sha256"], f"{it['folder']}: rights proof differs")
        pk = json.loads(packet.read_text(encoding="utf-8-sig"))
        demand(pk.get("source_commit") == it["source_commit"], f"{it['folder']}: source commit differs")
        demand(on_main(it["source_commit"]), f"{it['folder']}: reviewed source commit is not on main")
        with glb.open("rb") as f:
            demand(f.read(4) == b"glTF", f"{it['folder']}: not a binary glTF")
        details = stage_fn(packet, glb, family=it["family"], form=it["form"], version=it["version"],
                           rights_path=rights, out=work / "_unused", dry_run=True)
        demand(details.get("glb_sha256") == it["glb_sha256"], f"{it['folder']}: staged digest mismatch")
        checked.append({"folder": it["folder"], "key": details["key"]})
    return {"status": "verified", "queue_id": q["queue_id"], "queue_sha256": sha_bytes(raw),
            "count": len(checked), "items": checked}


# ----------------------------------------------------------------- upload (CI, secret)

def remote_sha(url, timeout=70):
    try:
        with urlopen(Request(url, method="GET"), timeout=timeout) as resp:
            h = hashlib.sha256()
            for chunk in iter(lambda: resp.read(1 << 20), b""):
                h.update(chunk)
            return h.hexdigest()
    except HTTPError as e:
        if e.code == 404:
            return None
        raise


def remote_sha_after_write(url, *, fetch=remote_sha, attempts=12, wait=lambda n: time.sleep(min(2 * n, 15))):
    """Vercel Blob can 404 for a few seconds after a successful put (read-after-write
    propagation). Retry the HTTPS GET with backoff (about 2 minutes in total); every
    attempt uses a fresh cache-busting query so a cached 404 is never re-read."""
    for n in range(1, attempts + 1):
        digest = fetch(f"{url}?rw={os.getenv('GITHUB_RUN_ID', 'local')}-{n}")
        if digest is not None:
            return digest
        if n < attempts:
            wait(n)
    raise QueueRejected(f"Remote object still missing after {attempts} reads: {url}")


def upload(queue_path, work, receipts, *, stage_fn=None, fetch=remote_sha):
    q, _ = load_bound_queue(queue_path)
    if stage_fn is None:
        from stage_blob import stage as stage_fn  # noqa: PLC0415
    from production_release_guard import read_json  # noqa: PLC0415
    host = read_json(ROOT / "catalog/release_storage_policy.v1.json")["connected_blob_public_host"]
    receipts = Path(receipts)
    receipts.mkdir(parents=True, exist_ok=True)
    out = []
    for it in q["items"]:
        d = Path(work) / it["folder"]
        glb = d / "asset.glb"
        demand(sha_file(glb) == it["glb_sha256"], f"{it['folder']}: GLB changed after verification")
        key = f"interior/{it['family']}/{it['form']}/{it['version']}/{it['glb_sha256']}.glb"
        url = f"https://{host}/{key}"
        existing = fetch(f"{url}?verify={os.getenv('GITHUB_RUN_ID', 'local')}-{it['glb_sha256'][:12]}")
        demand(existing in (None, it["glb_sha256"]), f"{it['folder']}: remote object exists with different bytes")
        kwargs = dict(family=it["family"], form=it["form"], version=it["version"],
                      rights_path=d / "rights_verified.json",
                      out=receipts / f"{it['folder']}.staged.json", dry_run=False,
                      download=lambda u: remote_sha_after_write(u, fetch=fetch))
        if existing:
            res = stage_fn(d / "stage3.packet.json", glb, upload=lambda _p, _k: url, **kwargs)
            mode = "reconciled_existing"
        else:
            res = stage_fn(d / "stage3.packet.json", glb, **kwargs)
            mode = "uploaded"
        demand(res.get("remote_sha256") == it["glb_sha256"], f"{it['folder']}: remote SHA mismatch")
        out.append({"folder": it["folder"], "mode": mode, "url": res["staged_url"],
                    "remote_sha256": res["remote_sha256"]})
    summary = {"schema_version": "interior.release-queue-receipt.v1", "queue_id": q["queue_id"],
               "state": "staged_not_published", "count": len(out), "items": out,
               "run": {k: os.getenv(k) for k in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_SHA", "GITHUB_ACTOR")}}
    (receipts / "summary.json").write_bytes(canonical(summary))
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--pack", nargs="+", required=True)
    m.add_argument("--tag", required=True)
    m.add_argument("--out-bundle", required=True)
    m.add_argument("--out-queue", required=True)
    m.add_argument("--version", default="1.0.0")
    v = sub.add_parser("verify")
    v.add_argument("--queue", required=True)
    v.add_argument("--bundle", required=True)
    v.add_argument("--work", required=True)
    v.add_argument("--main-ref", default="origin/main")
    dsc = sub.add_parser("describe", help="validate a queue and print 'tag asset' for the workflow")
    dsc.add_argument("--queue", required=True)
    u = sub.add_parser("upload")
    u.add_argument("--queue", required=True)
    u.add_argument("--work", required=True)
    u.add_argument("--receipts", required=True)
    a = p.parse_args()
    try:
        if a.cmd == "make":
            r = make(a.pack, tag=a.tag, out_bundle=a.out_bundle, out_queue=a.out_queue, version=a.version)
        elif a.cmd == "describe":
            q, _ = load_bound_queue(a.queue)
            print(q["release_tag"], q["bundle_asset"])
            return 0
        elif a.cmd == "verify":
            r = verify(a.queue, a.bundle, a.work, main_ref=a.main_ref)
        else:
            r = upload(a.queue, a.work, a.receipts)
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    except (QueueRejected, ValueError, OSError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError) as e:
        print(json.dumps({"status": "blocked", "reason": str(e)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
