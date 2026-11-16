"""Owner-authorized, expiring exact-SHA ingress. Blob credentials never leave runtime.
A durable close marker revokes this batch across ALL deployments, including old URLs.
No creation of public MCP upload tools; staging never means Published.
"""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import hashlib, hmac, json, os, re, zlib
import httpx
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from vercel.blob import put_blob

router = APIRouter(include_in_schema=False)
ALLOWED = json.loads(Path(__file__).with_name('_release_ingress_allowlist_20261116.json').read_text())
AUTH_SHA = os.getenv('INTERIOR_RELEASE_20261116_AUTH_SHA256', '')
DEADLINE = datetime(2026, 11, 17, 0, 0, tzinfo=timezone.utc)
HOST = 'vlwyg51hasygvszb.public.blob.vercel-storage.com'
MAX_PAYLOAD = 4_200_000
CLOSE_KEY = 'interior/release-control/20261116-ready12-closed.json'
BASE = '/api/internal/release-ingress-20261116'


def reply(code, status):
    return JSONResponse({'ok': False, 'code': code}, status_code=status,
                        headers={'Cache-Control': 'no-store'})


def authenticated(request):
    token = request.headers.get('x-interior-batch-capability', '')
    return (datetime.now(timezone.utc) < DEADLINE
            and re.fullmatch(r'[a-f0-9]{64}', AUTH_SHA) is not None
            and AUTH_SHA != '0' * 64 and 50 <= len(token) <= 128
            and hmac.compare_digest(hashlib.sha256(token.encode()).hexdigest(), AUTH_SHA))


async def is_closed():
    # No cache: closing a batch must also revoke previously deployed function versions.
    async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
        r = await client.get('https://' + HOST + '/' + CLOSE_KEY,
                             params={'check': datetime.now(timezone.utc).timestamp()},
                             headers={'Cache-Control': 'no-cache'})
    if r.status_code == 200:
        return True
    if r.status_code == 404:
        return False
    raise RuntimeError('Release state unavailable')


def valid_item(item):
    return (isinstance(item, dict) and type(item.get('bytes')) is int
            and 12 <= item['bytes'] <= 8_000_000
            and all(isinstance(item.get(k), str) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,80}', item[k])
                    for k in ('family', 'form')) and item.get('version') == '1.0.0')


@router.post(BASE + '/close')
async def close_batch(request: Request):
    if not authenticated(request):
        return reply('DENIED', 403)
    try:
        if not await is_closed():
            stored = await put_blob(CLOSE_KEY, b'{"closed":true}', access='public',
                                    content_type='application/json', add_random_suffix=False,
                                    allow_overwrite=False, cache_control_max_age=0)
            if stored.url != 'https://' + HOST + '/' + CLOSE_KEY:
                return reply('STORAGE_HOST_OR_KEY_MISMATCH', 502)
        if not await is_closed():
            return reply('CLOSE_NOT_CONFIRMED', 503)
    except Exception:
        return reply('CLOSE_NOT_CONFIRMED', 503)
    return JSONResponse({'ok': True, 'status': 'closed'}, headers={'Cache-Control': 'no-store'})


@router.post(BASE + '/{digest}')
async def stage_exact_ready_model(digest: str, request: Request):
    if not authenticated(request):
        return reply('DENIED', 403)
    item = ALLOWED.get(digest)
    if not re.fullmatch(r'[a-f0-9]{64}', digest) or not valid_item(item):
        return reply('SHA_NOT_ALLOWLISTED', 404)
    try:
        if await is_closed():
            return reply('BATCH_CLOSED', 410)
    except Exception:
        return reply('RELEASE_STATE_UNAVAILABLE', 503)
    size = item['bytes']
    try:
        length = int(request.headers.get('content-length', '-1'))
    except ValueError:
        length = -1
    if length < 12 or length > MAX_PAYLOAD:
        return reply('COMPRESSED_LENGTH_INVALID', 413)
    if request.headers.get('content-type', '').split(';')[0] != 'application/zlib':
        return reply('CONTENT_TYPE_INVALID', 415)
    compressed = bytearray()
    async for chunk in request.stream():
        if len(compressed) + len(chunk) > min(length, MAX_PAYLOAD):
            return reply('BODY_TOO_LARGE', 413)
        compressed.extend(chunk)
    if len(compressed) != length:
        return reply('BODY_TRUNCATED', 422)
    try:
        dec = zlib.decompressobj()
        raw = dec.decompress(compressed, size + 1)
        # Never call unbounded flush() on attacker-controlled compressed input.
        if dec.unconsumed_tail or dec.unused_data or not dec.eof or len(raw) != size:
            raise ValueError('size or trailing data invalid')
    except (ValueError, zlib.error):
        return reply('INVALID_COMPRESSED_GLB', 422)
    if (len(raw) < 12 or raw[:4] != b'glTF' or int.from_bytes(raw[4:8], 'little') != 2
            or int.from_bytes(raw[8:12], 'little') != len(raw)
            or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), digest)):
        return reply('GLB_SHA_MISMATCH', 422)
    key = f"interior/{item['family']}/{item['form']}/1.0.0/{digest}.glb"
    try:
        # Recheck immediately before the immutable write; close is idempotent.
        if await is_closed():
            return reply('BATCH_CLOSED', 410)
        stored = await put_blob(key, raw, access='public', content_type='model/gltf-binary',
                                add_random_suffix=False, allow_overwrite=False)
    except Exception:
        return reply('BLOB_STORAGE_ERROR', 503)
    parts = urlsplit(stored.url)
    if parts.scheme != 'https' or parts.netloc != HOST or parts.path != '/' + key or parts.query or parts.fragment:
        return reply('STORAGE_HOST_OR_KEY_MISMATCH', 502)
    return JSONResponse({'ok': True, 'status': 'staged_not_published', 'sha256': digest,
                         'bytes': size, 'url': stored.url}, headers={'Cache-Control': 'no-store'})
