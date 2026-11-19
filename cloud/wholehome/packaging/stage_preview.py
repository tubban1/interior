"""Stage the V2 preview source tree. The V1 project is never touched.

V1 (unchanged): Vercel Git deployment, root ``cloud/``; ``cloud/.vercelignore``
excludes ``/wholehome`` so the V1 bundle cannot carry V2.

V2 preview: a SEPARATE Vercel project that is NOT Git-connected. It is only
deployed with the CLI from the directory this script writes:

    python cloud/wholehome/packaging/stage_preview.py --out build/v2-preview
    vercel deploy build/v2-preview --project interior-v2-preview   # needs owner approval

The staged tree = git-tracked files of ``cloud/`` at HEAD, plus its own
``.vercelignore`` (which does NOT exclude ``wholehome``), its own
``vercel.json``, a ``main.py`` that serves only the internal V2 preview app (no
V1 MCP, no public tools), and ``BUILD_INFO.json`` with the SHA-256 of every file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[3]
V2_IGNORE = "# Interior V2 preview bundle: wholehome is REQUIRED here.\n__pycache__\n*.pyc\n"
V2_VERCEL = {"$schema": "https://openapi.vercel.sh/vercel.json", "framework": "fastapi", "regions": ["fra1"]}
V2_MAIN = ('"""Interior V2 INTERNAL preview entrypoint (staged bundle only). No V1 MCP routes."""\n'
           "from wholehome.preview_app import app  # noqa: F401\n")


def tracked_cloud_files(ref: str = "HEAD") -> list[str]:
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, "cloud/"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.split()
    return sorted(p for p in out if p.startswith("cloud/"))


def stage(out: pathlib.Path, ref: str = "HEAD") -> dict:
    out = out.resolve()
    if out == ROOT or ROOT / "cloud" in (out, *out.parents):
        raise SystemExit("refusing to stage inside cloud/ or over the repository")
    if out.exists():
        # Only ever delete a directory this script produced (BUILD_INFO.json with our
        # schema) or an empty one; anything else is refused, never wiped.
        marker = out / "BUILD_INFO.json"
        ours = marker.is_file() and '"interior.v2.preview.build.v0"' in marker.read_text(encoding="utf-8")
        if any(out.iterdir()) and not ours:
            raise SystemExit(f"refusing to overwrite non-staging directory: {out}")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    files = {}
    for rel in tracked_cloud_files(ref):
        data = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=ROOT, capture_output=True, check=True).stdout
        dest = rel[len("cloud/"):]
        if dest in (".vercelignore", "vercel.json", "main.py"):
            continue  # replaced by V2-specific files below
        (out / dest).parent.mkdir(parents=True, exist_ok=True)
        (out / dest).write_bytes(data)
    (out / ".vercelignore").write_text(V2_IGNORE, encoding="utf-8")
    (out / "vercel.json").write_text(json.dumps(V2_VERCEL, indent=2) + "\n", encoding="utf-8")
    (out / "main.py").write_text(V2_MAIN, encoding="utf-8")
    for p in sorted(out.rglob("*")):
        if p.is_file():
            files[p.relative_to(out).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    commit = subprocess.run(["git", "rev-parse", ref], cwd=ROOT, capture_output=True, text=True,
                            check=True).stdout.strip()
    info = {"schema": "interior.v2.preview.build.v0", "source_commit": commit, "file_count": len(files),
            "tree_sha256": hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest(), "files": files}
    (out / "BUILD_INFO.json").write_text(json.dumps(info, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref", default="HEAD")
    a = ap.parse_args()
    i = stage(pathlib.Path(a.out), a.ref)
    print(json.dumps({k: i[k] for k in ("source_commit", "file_count", "tree_sha256")}, indent=1))
