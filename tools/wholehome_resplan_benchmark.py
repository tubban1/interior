"""Offline, source-verified benchmark of genuine ResPlan vector floorplan geometry.

Never distributes raw ResPlan polygons, never feeds real data to production,
and never equates shape validation with room planning or furnished 3D success.

Dataset: https://github.com/m-agour/ResPlan (ResPlan.zip, CC BY 4.0).
The SHA-256 below pins the manually reviewed archive. Restricted pickle
globals and archive structure are enforced before decoding. Still use only
on an isolated research computer, not as a public upload parser.

Source polygon: ResPlan 'inner' (usable floor, NOT the real facade).
Pixels are normalized with declared net_area or total area as a *proxy*
to exercise the geometry engine. Gross proxy metric is never claimed to
be a measured net area, and no source coordinates are uploaded.

Run:
  python tools/wholehome_resplan_benchmark.py --zip /tmp/ResPlan.zip --all
  python tools/wholehome_resplan_benchmark.py --zip /tmp/ResPlan.zip --limit 500
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import io
import json
import math
from pathlib import Path
import pickle
import random
import sys
import time
import zipfile

import numpy as np
import shapely.io

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))
from wholehome.curved_geometry import SCHEMA as BOUNDARY_SCHEMA, CurveError
from wholehome.realworld_profile import SCHEMA as SITE_SCHEMA, audit

ARCHIVE_SHA256 = "f718de8865e51bbe93b49b584798e3c536ed6b4b8a5d32f01b56812f389aeb46"
MAX_ZIP_BYTES = 115_000_000
MAX_UNPACKED_BYTES = 300_000_000
SOURCE = "https://github.com/m-agour/ResPlan"
PROVENANCE = "ResPlan inner polygon vector, not a measured external facade"


class RestrictedResPlanUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        # The reviewed archive uses exactly these three GLOBAL references.
        # Do not add builtins.eval, arbitrary import or helper callbacks.
        allowed = {
            ("shapely.io", "from_wkb"): shapely.io.from_wkb,
            ("numpy._core.multiarray", "scalar"): np._core.multiarray.scalar,
            ("numpy", "dtype"): np.dtype,
        }
        if (module, name) not in allowed:
            raise ValueError(f"unexpected pickle class {module}.{name}")
        return allowed[(module, name)]


def load_verified(path: Path) -> list:
    if not path.is_file() or path.stat().st_size > MAX_ZIP_BYTES:
        raise ValueError("missing or oversized ResPlan.zip")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            digest.update(chunk)
    if digest.hexdigest() != ARCHIVE_SHA256:
        raise ValueError("ResPlan archive SHA-256 differs from reviewed source")
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        if len(members) != 1 or members[0].filename != "ResPlan.pkl":
            raise ValueError("unexpected ResPlan archive members")
        if members[0].file_size > MAX_UNPACKED_BYTES:
            raise ValueError("oversized ResPlan pickle")
        plans = RestrictedResPlanUnpickler(io.BytesIO(archive.read("ResPlan.pkl"))).load()
    if not isinstance(plans, list) or len(plans) != 17000:
        raise ValueError("reviewed ResPlan archive must contain 17000 plans")
    return plans


def site_from_plan(plan: dict) -> tuple[dict, str, str, int]:
    """Convert ONE complete, unambiguous inner polygon to conceptual geometry.

    Never discard secondary components, inner holes, or structural evidence;
    such plans count as unsupported instead of calling a partial extract
    a successful complete shape.
    """
    geom = plan.get("inner")
    if geom is None or geom.is_empty:
        raise ValueError("EMPTY_INNER")
    parts = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    if len(parts) != 1:
        raise ValueError("MULTIPOLYGON_OUTLINE")
    poly = parts[0]
    if poly.geom_type != "Polygon":
        raise ValueError("INVALID_INNER_GEOMETRY")
    if poly.interiors:
        raise ValueError("VOID_SEMANTICS_UNKNOWN")
    if not poly.is_valid or poly.area <= 1e-8:
        raise ValueError("INVALID_SOURCE_POLYGON")
    coords = list(poly.exterior.coords)[:-1]
    if len(coords) < 3 or len(coords) > 128:
        raise ValueError("SOURCE_VERTEX_LIMIT")
    net_area = plan.get("net_area")
    gross_area = plan.get("area")
    metric = float(net_area) if type(net_area) in (float, int, np.float64) else float("nan")
    if math.isfinite(metric) and metric > 0:
        provenance = "net_area"
    else:
        metric = float(gross_area) if type(gross_area) in (float, int, np.float64) else float("nan")
        if not math.isfinite(metric) or metric <= 0:
            raise ValueError("NO_RELIABLE_METRIC_AREA")
        provenance = "gross_area_proxy_not_measured_net"
    scale = math.sqrt(metric * 10000 / poly.area)
    minx, miny, _, _ = poly.bounds
    points = [(round((float(x) - minx) * scale, 7),
               round((float(y) - miny) * scale, 7)) for x, y in coords]
    # ResPlan raster-vector annotations sometimes contain duplicated vertices
    # or edges shorter than 0.01cm after metric normalisation. Remove only
    # zero-length geometric evidence in this *research importer*, record its
    # count, and verify the resulting polygon area is unchanged. Never use
    # this cleaner to silently alter a user-measured architectural wall.
    cleaned = []
    for point in points:
        if not cleaned or math.dist(point, cleaned[-1]) > 0.01:
            cleaned.append(point)
    if len(cleaned) > 1 and math.dist(cleaned[0], cleaned[-1]) <= 0.01:
        cleaned.pop()
    removed = len(points) - len(cleaned)
    if len(cleaned) < 3:
        raise ValueError("SOURCE_DEGENERATE_AFTER_CLEANUP")
    from shapely.geometry import Polygon as _Polygon
    clean_poly = _Polygon(cleaned)
    if (not clean_poly.is_valid or clean_poly.is_empty or
            abs(clean_poly.area - metric * 10000) / (metric * 10000) > 0.0001):
        raise ValueError("SOURCE_CLEANUP_AREA_DRIFT")
    lines = [{"kind": "line", "start_cm": list(a), "end_cm": list(b)}
             for a, b in zip(cleaned, cleaned[1:] + cleaned[:1])]
    boundary = {"schema": BOUNDARY_SCHEMA, "coordinate_basis": "concept", "segments": lines}
    site = {
        "schema": SITE_SCHEMA,
        "jurisdiction": {"country": None},
        "required_features": [],
        "storeys": [{"id": "level_0", "elevation_cm": 0, "clear_height_cm": 270,
                    "envelope": boundary}],
        "vertical_connections": [],
    }
    exact_geometry_digest = hashlib.sha256(poly.wkb).hexdigest()
    return site, provenance, exact_geometry_digest, removed


def evaluate(path: Path, *, limit: int = 500, seed: int = 20261129) -> dict:
    plans = load_verified(path)
    if limit < 0 or limit > len(plans):
        raise ValueError("limit must be within 0..17000 (0 means all)")
    indexes = list(range(len(plans))) if limit == 0 else sorted(random.Random(seed).sample(range(len(plans)), limit))
    failed = Counter()
    families = Counter()
    metric_sources = Counter()
    accepted = 0
    cleaned_records = 0
    removed_short_edges = 0
    seen_polygons = set()
    start = time.monotonic()
    for index in indexes:
        try:
            site, area_source, fingerprint, micro_removed = site_from_plan(plans[index])
            if fingerprint in seen_polygons:
                failed["DUPLICATE_EXACT_VECTOR"] += 1
                continue
            seen_polygons.add(fingerprint)
            result = audit(site)
            accepted += 1
            cleaned_records += int(micro_removed > 0)
            removed_short_edges += micro_removed
            families[result["storeys"][0]["shape"]["family"]] += 1
            metric_sources[area_source] += 1
        except CurveError as exc:
            failed[exc.code] += 1
        except ValueError as exc:
            known = {
                "EMPTY_INNER", "MULTIPOLYGON_OUTLINE", "INVALID_INNER_GEOMETRY",
                "VOID_SEMANTICS_UNKNOWN", "INVALID_SOURCE_POLYGON",
                "SOURCE_VERTEX_LIMIT", "NO_RELIABLE_METRIC_AREA",
                "SOURCE_DEGENERATE_AFTER_CLEANUP", "SOURCE_CLEANUP_AREA_DRIFT",
            }
            failed[str(exc) if str(exc) in known else "SOURCE_VALIDATION_ERROR"] += 1
        except (TypeError, KeyError, AttributeError, OverflowError):
            failed["MALFORMED_SOURCE_RECORD"] += 1
    evaluated = len(indexes)
    return {
        "schema": "interior.resplan.geometry_benchmark.v1",
        "source": SOURCE,
        "data_license": "CC-BY-4.0",
        "sha256": ARCHIVE_SHA256,
        "sampling_seed": seed,
        "dataset_total_plans": len(plans),
        "evaluated_plan_count": evaluated,
        "geometry_accepted": accepted,
        "geometry_rejected": evaluated - accepted,
        "source_annotation_records_with_sub_0_01cm_edges_removed": cleaned_records,
        "source_annotation_micro_edges_removed": removed_short_edges,
        "geometry_acceptance_fraction": round(accepted / evaluated, 6) if evaluated else None,
        "plan_area_metric_sources_on_success": dict(sorted(metric_sources.items())),
        "source_shape_family_on_success": dict(sorted(families.items())),
        "failure_codes": dict(sorted(failed.items())),
        "metric_note": "ResPlan inner-vector pixels scaled using net_area or an explicitly labelled gross proxy; neither is an independently surveyed facade",
        "full_3d_completed": 0,
        "editable_furnished_home_completed": 0,
        "population_representativeness": "not established: ResPlan cohort only, no global prevalence inference",
        "production_approved": False,
        "elapsed_seconds": round(time.monotonic() - start, 3),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, required=True, help="Reviewed, local ResPlan.zip")
    parser.add_argument("--limit", type=int, default=500, help="deterministic cases, 0=all 17000")
    parser.add_argument("--seed", type=int, default=20261129)
    parser.add_argument("--output", type=Path, help="optional metadata-only JSON report")
    args = parser.parse_args()
    report = evaluate(args.zip, limit=args.limit, seed=args.seed)
    result = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
