"""Short-lived exact-SHA upload ingress for independently reviewed Stage-3 Ready
GLBs of the 2026-11-16 release campaign (same design as the 2026-11-14 one-use
ingress that staged 103 assets). The Blob credential stays inside the Vercel
runtime; the operator holds only a one-time capability whose SHA-256 is pinned
here. Uploaded bytes stay immutable, staged-not-published Blob objects; a
separate seven-gate Stage-5 admission is still required to publish anything.
No anonymous uploads, overwrite, unlisted SHA, arbitrary paths or secret logging.
"""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import hashlib, hmac, json, zlib
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from vercel.blob import put_blob

router = APIRouter(include_in_schema=False)
ALLOWED = json.loads(Path(__file__).with_name("_release_ingress_allowlist_20261116.json").read_text())
AUTH_SHA = "0" * 64  # replaced with the operator capability SHA-256 before deploy
DEADLINE = datetime(2026, 11, 20, 0, 0, tzinfo=timezone.utc)
HOST = "vlwyg51hasygvszb.public.blob.vercel-storage.com"
MAX_PAYLOAD = 4200000


@router.post("/api/internal/release-ingress-20261116/{digest}")
async def stage_exact_ready_model(digest: str, request: Request):
    token = request.headers.get("x-interior-batch-capability", "")
    if (datetime.now(timezone.utc) >= DEADLINE or not 50 <= len(token) <= 128
            or not hmac.compare_digest(hashlib.sha256(token.encode()).hexdigest(), AUTH_SHA)):
        return JSONResponse({"ok": False, "code": "DENIED"}, status_code=403)
    item = ALLOWED.get(digest)
    if item is None:
        return JSONResponse({"ok": False, "code": "SHA_NOT_ALLOWLISTED"}, status_code=404)
    size = int(item["bytes"])
    try:
        length = int(request.headers.get("content-length", "-1"))
    except ValueError:
        length = -1
    if length < 12 or length > MAX_PAYLOAD:
        return JSONResponse({"ok": False, "code": "COMPRESSED_LENGTH_INVALID"}, status_code=413)
    if request.headers.get("content-type", "").split(";")[0] != "application/zlib":
        return JSONResponse({"ok": False, "code": "CONTENT_TYPE_INVALID"}, status_code=415)
    compressed = await request.body()
    if len(compressed) != length:
        return JSONResponse({"ok": False, "code": "BODY_TRUNCATED"}, status_code=422)
    try:
        dec = zlib.decompressobj()
        raw = dec.decompress(compressed, size + 1)
        invalid = dec.unconsumed_tail or dec.unused_data or not dec.eof or dec.flush()
        if invalid or len(raw) != size:
            raise ValueError("size or trailing data invalid")
    except (ValueError, zlib.error):
        return JSONResponse({"ok": False, "code": "INVALID_COMPRESSED_GLB"}, status_code=422)
    if (len(raw) < 12 or raw[:4] != b"glTF"
            or int.from_bytes(raw[4:8], "little") != 2
            or int.from_bytes(raw[8:12], "little") != len(raw)
            or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), digest)):
        return JSONResponse({"ok": False, "code": "GLB_SHA_MISMATCH"}, status_code=422)
    key = f"interior/{item['family']}/{item['form']}/{item.get('version', '1.0.0')}/{digest}.glb"
    try:
        stored = await put_blob(key, raw, access="public", content_type="model/gltf-binary",
                                add_random_suffix=False, allow_overwrite=False)
    except Exception:
        return JSONResponse({"ok": False, "code": "BLOB_STORAGE_ERROR"}, status_code=503)
    url = stored.url
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname != HOST or parts.path != "/" + key or parts.query or parts.fragment:
        return JSONResponse({"ok": False, "code": "STORAGE_HOST_OR_KEY_MISMATCH"}, status_code=502)
    return JSONResponse({"ok": True, "status": "staged_not_published", "sha256": digest,
                         "bytes": size, "url": url}, headers={"Cache-Control": "no-store"})
