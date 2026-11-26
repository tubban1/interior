"""Top-down SVG of an evaluated floor, drawn only from computed geometry.

Every shape comes from the evaluation result: wall solids from the WallGraph,
room fills from net polygons, openings from graph centrelines, furniture from
V1-compiled footprints translated into the floor frame. Nothing is hand-placed.
"""
from __future__ import annotations

import math
from xml.sax.saxutils import escape

from . import wallgraph as wg

PALETTE = ["#EAF2E3", "#E6EEF7", "#F7EEDF", "#F3E6EE", "#E9E6F5", "#E3F1EF"]
MARGIN = 90


def _fmt(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _label(graph) -> str:
    return "M1b flush faces" if graph.get("wall_alignment") == "flush_room_faces" else "M0.5"


def render(result: dict, title: str | None = None) -> str:
    """``title`` (optional, M2) replaces the default heading text only."""
    graph = result["graph"]
    solids = [w["solid_rect_cm"] for w in graph["walls"]]
    x0 = min(s[0] for s in solids); y0 = min(s[1] for s in solids)
    x1 = max(s[2] for s in solids); y1 = max(s[3] for s in solids)
    W = x1 - x0 + 2 * MARGIN
    H = y1 - y0 + 2 * MARGIN + 150

    def X(x): return _fmt(x - x0 + MARGIN)
    def Y(y): return _fmt(y1 - y + MARGIN)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_fmt(W)} {_fmt(H)}" '
           f'width="{_fmt(W)}" height="{_fmt(H)}" font-family="Helvetica, Arial, sans-serif">',
           f'<rect x="0" y="0" width="{_fmt(W)}" height="{_fmt(H)}" fill="#FFFFFF"/>',
           f'<text x="{MARGIN}" y="40" font-size="26" font-weight="bold" fill="#222">'
           f'{escape(title or (str(result["plan_id"]) + " — WallGraph " + _label(graph)))} '
           f'(computed geometry, 1 unit = 1 cm)</text>']
    # rooms (net polygons)
    rooms = {r["id"]: r for r in graph["rooms"]}
    for i, r in enumerate(graph["rooms"]):
        pts = " ".join(f"{X(p[0])},{Y(p[1])}" for p in r["net_polygon_cm"])
        out.append(f'<polygon points="{pts}" fill="{PALETTE[i % len(PALETTE)]}" stroke="none" data-room="{r["id"]}"/>')
    # door clear zones
    gates = {g_["id"]: g_ for g_ in result.get("gates", [])}
    for z in gates.get("G6_passage", {}).get("detail", {}).get("door_clear_zones", []):
        a, b, c, d = z["clear_zone_floor_cm"]
        out.append(f'<rect x="{X(a)}" y="{Y(d)}" width="{_fmt(c - a)}" height="{_fmt(d - b)}" fill="#2E9E5B" '
                   f'fill-opacity="0.12" stroke="#2E9E5B" stroke-dasharray="6 4" stroke-width="1.5"/>')
    # M2 phase 2 overlays, drawn only when V2 fixture data is present (older
    # results render byte-identically): use zones and reserved stations.
    v2 = False
    for room in result.get("rooms", []):
        fz = room["furnishing"]
        for z in fz.get("use_zones", []) + fz.get("reserved_zones", []):
            v2 = True
            a, b, c, d = z["floor_cm"]
            out.append(f'<rect x="{X(a)}" y="{Y(d)}" width="{_fmt(c - a)}" height="{_fmt(d - b)}" fill="#7B4FB8" '
                       f'fill-opacity="0.10" stroke="#7B4FB8" stroke-dasharray="3 3" stroke-width="1.2" '
                       f'data-use-zone="{escape(z["name"])}"/>')
    # furniture
    for room in result.get("rooms", []):
        for it in room["furnishing"].get("items", []):
            a, b, c, d = it["footprint_floor_cm"]
            fill = "#D9C3A5" if it["mount"] == "floor" else "#C9D6E8"
            out.append(f'<rect x="{X(a)}" y="{Y(d)}" width="{_fmt(c - a)}" height="{_fmt(d - b)}" fill="{fill}" '
                       f'fill-opacity="0.85" stroke="#7A5530" stroke-width="1.5" data-asset="{escape(it["asset_id"])}"/>')
            fs = max(9, min(14, (c - a) / 7))
            out.append(f'<text x="{X((a + c) / 2)}" y="{Y((b + d) / 2)}" font-size="{_fmt(fs)}" fill="#4A3320" '
                       f'text-anchor="middle" dominant-baseline="middle">{escape(it["family"])}</text>')
    for room in result.get("rooms", []):
        for st in room["furnishing"].get("stations", []):
            a, b, c, d = st["footprint_floor_cm"]
            out.append(f'<rect x="{X(a + 6)}" y="{Y(d - 6)}" width="{_fmt(c - a - 12)}" height="{_fmt(d - b - 12)}" '
                       f'fill="none" stroke="#D9822B" stroke-width="2.5" stroke-dasharray="5 3" '
                       f'data-station="{escape(st["station"])}"/>')
            out.append(f'<text x="{X((a + c) / 2)}" y="{Y(b + 10)}" font-size="10" fill="#B5651D" '
                       f'text-anchor="middle">{escape(st["station"])}: asset gap</text>')
    # wall solids
    for w in graph["walls"]:
        a, b, c, d = w["solid_rect_cm"]
        col = "#2B2B2B" if w["kind"] == "exterior" else "#5A5A5A"
        out.append(f'<rect x="{X(a)}" y="{Y(d)}" width="{_fmt(c - a)}" height="{_fmt(d - b)}" fill="{col}" '
                   f'data-wall="{w["id"]}"/>')
    walls = {w["id"]: w for w in graph["walls"]}
    # openings: cut + symbol
    for o in graph["openings"]:
        w = walls[o["wall"]]
        h = w["thickness_cm"] / 2
        (p, q) = o["centerline_cm"]
        horiz = w["start_cm"][1] == w["end_cm"][1]
        f_lo, f_hi = wg.wall_face_span(w)   # == centre -/+ h for centred walls
        if horiz:
            a, c = sorted((p[0], q[0])); b, d = f_lo, f_hi
        else:
            b, d = sorted((p[1], q[1])); a, c = f_lo, f_hi
        out.append(f'<rect x="{X(a)}" y="{Y(d)}" width="{_fmt(c - a)}" height="{_fmt(d - b)}" fill="#FFFFFF"/>')
        if o["type"] == "door":
            # swing arc into the first listed room side (exterior doors swing inward)
            rid = o["spaces"][0]
            r_ = o["width_cm"]
            if horiz:
                sign = 1 if (w["left"] == rid) else -1
                hx, hy = a, p[1] + sign * wg.face_offset(w, rid)
                ex, ey = a, hy + sign * r_
                tx, ty = a + r_, hy
            else:
                sign = -1 if (w["left"] == rid) else 1
                hx, hy = p[0] + sign * wg.face_offset(w, rid), b
                ex, ey = hx + sign * r_, b
                tx, ty = hx, b + r_
            sweep = 0
            out.append(f'<line x1="{X(hx)}" y1="{Y(hy)}" x2="{X(ex)}" y2="{Y(ey)}" stroke="#B03A2E" stroke-width="2.5"/>')
            out.append(f'<path d="M {X(ex)} {Y(ey)} A {_fmt(r_)} {_fmt(r_)} 0 0 {sweep} {X(tx)} {Y(ty)}" '
                       f'fill="none" stroke="#B03A2E" stroke-width="1.2" stroke-dasharray="4 3"/>')
        elif o["type"] in ("window", "french_window"):
            for f in (-h / 2, 0, h / 2):
                if horiz:
                    out.append(f'<line x1="{X(a)}" y1="{Y(p[1] + f)}" x2="{X(c)}" y2="{Y(p[1] + f)}" stroke="#3B7DD8" stroke-width="2"/>')
                else:
                    out.append(f'<line x1="{X(p[0] + f)}" y1="{Y(b)}" x2="{X(p[0] + f)}" y2="{Y(d)}" stroke="#3B7DD8" stroke-width="2"/>')
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        lx, ly = (mx, my + (h + 18) * (1 if horiz else 0)) if horiz else (mx + h + 8, my)
        out.append(f'<text x="{X(lx)}" y="{Y(ly)}" font-size="12" fill="#B03A2E" '
                   f'text-anchor="{"middle" if horiz else "start"}">{escape(o["id"])}</text>')
    # wall ids
    for w in graph["walls"]:
        (sx, sy), (ex, ey) = w["start_cm"], w["end_cm"]
        mx, my = (sx + ex) / 2, (sy + ey) / 2
        out.append(f'<text x="{X(mx)}" y="{Y(my)}" font-size="11" fill="#FFFFFF" text-anchor="middle" '
                   f'dominant-baseline="middle" font-weight="bold">{w["id"]}</text>')
    # room labels
    for r in graph["rooms"]:
        xs = [p[0] for p in r["net_polygon_cm"]]; ys = [p[1] for p in r["net_polygon_cm"]]
        cx, cy = (min(xs) + max(xs)) / 2, max(ys) - 40
        out.append(f'<text x="{X(cx)}" y="{Y(cy)}" font-size="20" font-weight="bold" fill="#1F3A2B" '
                   f'text-anchor="middle">{escape(r["name"])} · {escape(r["id"])}</text>')
        out.append(f'<text x="{X(cx)}" y="{Y(cy - 24)}" font-size="15" fill="#1F3A2B" text-anchor="middle">'
                   f'净面积 {r["net_area_m2"]:.2f} m²</text>')
    # scale bar + north + footer
    sb_y = y0 - 70
    out.append(f'<line x1="{X(x0)}" y1="{Y(sb_y)}" x2="{X(x0 + 100)}" y2="{Y(sb_y)}" stroke="#222" stroke-width="4"/>')
    out.append(f'<text x="{X(x0 + 50)}" y="{Y(sb_y - 22)}" font-size="13" text-anchor="middle">1 m</text>')
    nx, ny = x1 - 20, y1 + 60
    out.append(f'<path d="M {X(nx)} {Y(ny)} l -8 22 l 16 0 z" fill="#222"/>'
               f'<text x="{X(nx)}" y="{Y(ny - 40)}" font-size="13" text-anchor="middle">N (+y)</text>')
    area = gates.get("G4_area", {}).get("detail", {})
    passed = sum(1 for g_ in result.get("gates", []) if g_["pass"])
    foot = (f'gates {passed}/{len(result.get("gates", []))} · walls {len(graph["walls"])} '
            f'(interior {sum(1 for w in graph["walls"] if w["kind"] == "interior")}) · '
            f'gross {area.get("gross_m2")} m² = net {area.get("net_total_m2")} + walls {area.get("wall_m2")} · '
            f'closure {area.get("closure_error_ratio")} · items '
            f'{sum(len(r["furnishing"].get("items", [])) for r in result.get("rooms", []))}')
    out.append(f'<text x="{MARGIN}" y="{_fmt(H - 60)}" font-size="15" fill="#333">{escape(foot)}</text>')
    if result.get("fingerprint"):
        out.append(f'<text x="{MARGIN}" y="{_fmt(H - 34)}" font-size="12" fill="#666">result sha256 '
                   f'{result["fingerprint"]}</text>')
    out.append('<text x="{0}" y="{1}" font-size="12" fill="#666">legend: dark = exterior wall solid, grey = '
               'interior wall solid (one per WallGraph wall), red = door + swing, blue = window, green dashed = '
               '75 cm door clear zone, tan = floor furniture footprint</text>'.format(MARGIN, _fmt(H - 14)))
    if v2:
        out.append(f'<text x="{MARGIN}" y="64" font-size="12" fill="#666">phase 2: purple dashed = fixture use zone '
                   f'/ shower tray / toilet slot (kept free; G8 walks to each use zone with 70 cm clear width), '
                   f'orange dashed = reserved kitchen station with no published host asset</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"
