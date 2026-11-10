"""Remote-only ASGI authentication, expiring artifact links and file delivery."""
import hashlib
import hmac
import os
import pathlib
import re
import time
from urllib.parse import parse_qs, quote

from starlette.responses import FileResponse, PlainTextResponse

from .core import DATA, ROOT, Problem

PUBLIC_BASE = "https://interior.world2.co"
_ALLOWED_ARTIFACTS = {".png", ".glb", ".json"}
_SAFE_PART = re.compile(r"^[A-Za-z0-9_.-]+$")


def load_token():
    raw = os.environ.get("INTERIOR_MCP_BEARER_TOKEN")
    if not raw:
        filename = os.environ.get("INTERIOR_MCP_TOKEN_FILE", "")
        if not filename:
            raise RuntimeError("INTERIOR_MCP_TOKEN_FILE must identify a secret outside the repository")
        file = pathlib.Path(filename).resolve()
        if file == ROOT or ROOT in file.parents:
            raise RuntimeError("Bearer token file must be outside repository")
        raw = file.read_text(encoding="utf-8").strip()
    if len(raw) < 40:
        raise RuntimeError("Bearer token must contain at least 40 characters")
    return raw


class SignedArtifacts:
    def __init__(self, token):
        self.secret = hashlib.sha256(("interior-artifacts-v1:" + token).encode()).digest()

    @staticmethod
    def resolve_relative(relative):
        if (not relative or "\\" in relative or ":" in relative or
                any(not _SAFE_PART.fullmatch(p) or p in {".", ".."} for p in relative.split("/"))):
            return None
        file = (DATA / pathlib.Path(*relative.split("/"))).resolve()
        if not file.is_relative_to(DATA) or not file.is_file() or file.is_symlink():
            return None
        if file.suffix.lower() not in _ALLOWED_ARTIFACTS:
            return None
        return file

    def signature(self, relative, expires):
        return hmac.new(self.secret, f"{expires}\n{relative}".encode(), hashlib.sha256).hexdigest()

    def url(self, file):
        path = pathlib.Path(file).resolve()
        if not path.is_relative_to(DATA) or not path.is_file():
            raise Problem("INVALID_ARTIFACT", "Artifact is not inside the remote data root")
        relative = path.relative_to(DATA).as_posix()
        if self.resolve_relative(relative) is None:
            raise Problem("INVALID_ARTIFACT", "Artifact type or name is not allowed")
        expires = int(time.time()) + 900
        return f"{PUBLIC_BASE}/files/{quote(relative, safe='/')}?exp={expires}&sig={self.signature(relative, expires)}"

    def authorized_file(self, relative, query):
        file = self.resolve_relative(relative)
        if file is None:
            return None
        try:
            exp = int(query.get("exp", ["0"])[0])
            sig = query.get("sig", [""])[0]
        except (ValueError, TypeError, IndexError):
            return None
        now = time.time()
        if exp < now or exp > now + 900 or len(sig) != 64:
            return None
        return file if hmac.compare_digest(sig, self.signature(relative, exp)) else None


def sanitize_remote(result, signer):
    """Replace every local path in remote tool results; never send log paths."""
    def transform(value, key=""):
        if isinstance(value, dict):
            converted = {k: transform(v, k) for k, v in value.items() if k != "log"}
            if "glb" in value and isinstance(value["glb"], str):
                file = pathlib.Path(value["glb"])
                if file.is_file() and file.is_relative_to(DATA):
                    converted["glb_sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
            return converted
        if isinstance(value, list):
            return [transform(v) for v in value]
        if not isinstance(value, str):
            return value
        path = pathlib.Path(value)
        if path.is_absolute():
            if path.is_file() and path.is_relative_to(DATA) and path.suffix.lower() in _ALLOWED_ARTIFACTS:
                return signer.url(path)
            return "[local path withheld]"
        if re.search(r"(?i)[a-z]:[\\/]", value):
            return re.sub(r"(?i)[a-z]:[\\/][^\s,;)}\]]+", "[local path withheld]", value)
        return value
    return transform(result)


def require_safe_args(args):
    """Never accept caller-provided paths or refs in remote tool arguments."""
    def check(obj):
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key in {"ref", "path", "file", "file_path", "directory", "cwd", "output_path"}:
                    raise Problem("PATH_FORBIDDEN", "Remote tools do not accept filesystem paths", reference=key)
                check(value)
        elif isinstance(obj, (list, tuple)):
            for child in obj:
                check(child)
    check(args)


class AuthorizedHTTP:
    """ASGI wrapper; forwards lifespan unchanged and fails closed before FastMCP."""
    def __init__(self, app, token, signer):
        self.app = app
        self.token = ("Bearer " + token).encode()
        self.signer = signer

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        if path.startswith("/files/"):
            if scope.get("method") != "GET":
                reply = PlainTextResponse("Not found", status_code=404)
            else:
                relative = path[len("/files/"):]
                query = parse_qs(scope.get("query_string", b"").decode("ascii", errors="ignore"))
                file = self.signer.authorized_file(relative, query)
                reply = (FileResponse(file, headers={"Cache-Control": "private, no-store",
                                                     "X-Content-Type-Options": "nosniff"})
                         if file else PlainTextResponse("Not found", status_code=404))
            await reply(scope, receive, send)
            return
        headers = {k.lower(): v for k, v in scope.get("headers", [])}
        if not hmac.compare_digest(headers.get(b"authorization", b""), self.token):
            await PlainTextResponse("Unauthorized", status_code=401,
                                    headers={"WWW-Authenticate": "Bearer"})(scope, receive, send)
            return
        await self.app(scope, receive, send)
