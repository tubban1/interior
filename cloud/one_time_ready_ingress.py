"""Temporary one-time operator-authorized Stage-3 Ready GLB ingress.

No open asset upload: both complete SHA+byte size identities and a 384-bit
capability are required, and the capability is stored only on the operator Mac.
Remove this route from production as soon as the two bytes are independently
verified in Blob. Does not admit, publish or modify the cloud manifest.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import hmac
from urllib.parse import urlsplit

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from vercel.blob import put_blob

router = APIRouter(include_in_schema=False)
AUTH_SHA = "1959fba76e83d573babc25f55ffce1da212fd55611e2c59a6c1c31bf33997caa"
END_BEFORE = datetime(2026, 11, 15, 3, tzinfo=timezone.utc)
BLOB_HOST = "vlwyg51hasygvszb.public.blob.vercel-storage.com"
ALLOWED = {
    "72a44161caf3280610f01727ddd277a7d5794276864aeed29af08ffd6951e201":
        ("headboard", "freestanding", 949428),
    "3b486cc9e44505b84592be3ee26fa28ab6de0c1e66dca7c29b1cf1a732d6683e":
        ("bar_table", "rect", 603768),
}


@router.post("/api/internal/stage-ready-20261114/{digest}")
async def stage_exact_ready_glb(digest: str, request: Request):
    # Check cap BEFORE reading a byte; compare hashes with constant-time compare.
    token = request.headers.get("x-interior-stage-capability", "")
    if (datetime.now(timezone.utc) >= END_BEFORE
        or len(token) < 50 or len(token) > 128
        or not hmac.compare_digest(hashlib.sha256(token.encode("utf-8")).hexdigest(), AUTH_SHA)):
        return JSONResponse({"ok": False, "code": "DENIED"}, status_code=403,
                            headers={"Cache-Control":"no-store"})
    record = ALLOWED.get(digest)
    if not record:
        return JSONResponse({"ok": False, "code": "NOT_APPROVED_SHA"}, status_code=404)
    family, form, size = record
    if request.headers.get("content-length") != str(size):
        return JSONResponse({"ok": False, "code": "WRONG_LENGTH"}, status_code=413)
    if request.headers.get("content-type", "").split(";")[0] != "model/gltf-binary":
        return JSONResponse({"ok": False, "code": "WRONG_CONTENT_TYPE"}, status_code=415)

    data = await request.body()
    if (len(data) != size or len(data) < 20 or data[:4] != b"glTF"
        or int.from_bytes(data[4:8], "little") != 2
        or not hmac.compare_digest(hashlib.sha256(data).hexdigest(), digest)):
        return JSONResponse({"ok": False, "code": "WRONG_GLTF_SHA"}, status_code=422)

    key = f"interior/{family}/{form}/1.0.0/{digest}.glb"
    try:
        stored = await put_blob(key, data, access="public",
                                content_type="model/gltf-binary",
                                add_random_suffix=False, allow_overwrite=False)
    except Exception:
        # Never echo environment credentials, SDK request headers or caller token.
        return JSONResponse({"ok": False, "code": "STAGING_PROVIDER_ERROR"}, status_code=503)
    url = stored.url
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.hostname != BLOB_HOST or
        parsed.path != "/" + key or parsed.query or parsed.fragment):
        return JSONResponse({"ok": False, "code": "UNEXPECTED_BLOB_URL"}, status_code=502)
    # Client MUST perform a separate GET and compare SHA before accepting staging.
    return JSONResponse({"ok": True, "status": "staged_not_published",
                         "sha256": digest, "url": url, "bytes": size},
                        headers={"Cache-Control":"no-store"})
