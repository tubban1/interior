"""Single source of truth for the Interior editor's shared UI runtime.

MCP Apps run in an isolated iframe; same-origin /public imports do not work
there. Inline precisely the tested JavaScript runtimes into the exact same
HTML template used for Room, Home and future House scopes.
"""
from __future__ import annotations
from pathlib import Path
import base64
import gzip
from .ui_runtime_data import RUNTIMES

ROOT = Path(__file__).resolve().parents[1]
CARD = Path(__file__).parent / "ui" / "wholehome-card-v1.html"
MARKERS = {
    "/* INTERIOR_SHARED_THREE_RUNTIME */": ROOT / "public" / "interior-three-runtime.js",
    "/* INTERIOR_SHARED_UI_CORE */": ROOT / "public" / "interior-ui-core.js",
    "/* INTERIOR_SHARED_NAVIGATION */": ROOT / "public" / "interior-navigation.js",
    "/* INTERIOR_SHARED_HOUSE_VIEW */": ROOT / "public" / "interior-house-view.js",
}


def editor_html(transform=None) -> str:
    html = CARD.read_text(encoding="utf-8")
    if transform is not None:
        html = transform(html)
    for marker, path in MARKERS.items():
        if html.count(marker) != 1:
            raise RuntimeError("Interior UI template runtime marker missing or duplicated")
        runtime = gzip.decompress(base64.b64decode(RUNTIMES[path.name])).decode("utf-8")
        if "</script" in runtime.lower():
            raise RuntimeError("Unsafe inline script terminator in runtime")
        html = html.replace(marker, runtime)
    return html
