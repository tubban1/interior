"""Public legal and support pages for the Interior MCP product."""
from pathlib import Path
from fastapi import APIRouter
from fastapi.responses import HTMLResponse

HERE = Path(__file__).resolve().parent
router = APIRouter()


@router.get("/privacy", include_in_schema=False)
def privacy():
    return _page("privacy.html")


@router.get("/terms", include_in_schema=False)
def terms():
    return _page("terms.html")


@router.get("/support", include_in_schema=False)
def support():
    return _page("support.html")


@router.get("/contact", include_in_schema=False)
def contact():
    return _page("support.html")


def _page(file: str):
    return HTMLResponse((HERE / "ui" / file).read_text(encoding="utf-8"),
                        headers={"Cache-Control": "public,max-age=300",
                                 "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
                                 "X-Content-Type-Options": "nosniff"})
