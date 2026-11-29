"""Read-only audit of *supplied* source-labelled architectural plan cases.

Never calls synthetic test cases a measured worldwide prevalence estimate.
Real measurements must be supplied with provenance and a verified licence;
CubiCasa5K's CC BY-NC data is explicitly research-only, not commercial input.

Usage:
  python tools/wholehome_realworld_probe.py --input cases.jsonl --output summary.json
One NDJSON record:
  {"case_id":"...", "origin":"real", "license":"CC-BY-4.0",
   "source_url":"...", "site":{"schema":"interior.realworld.site.v1", ...}}
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))
from wholehome.curved_geometry import CurveError
from wholehome.realworld_profile import audit

_LICENSES = frozenset({"OWNED", "CONSENTED", "CC-BY-4.0", "SYNTHETIC"})
_NC = "CC-BY-NC-4.0"


def _source_ok(entry: dict, *, research_only: bool) -> bool:
    if not isinstance(entry, dict) or not isinstance(entry.get("case_id"), str):
        return False
    if entry.get("origin") not in ("real", "synthetic"):
        return False
    license_name = entry.get("license")
    if license_name not in _LICENSES and not (research_only and license_name == _NC):
        return False
    if entry["origin"] == "synthetic" and license_name != "SYNTHETIC":
        return False
    if entry["origin"] == "real" and (
        license_name == "SYNTHETIC" or not isinstance(entry.get("source_url"), str)
        or not entry["source_url"].startswith(("https://", "http://"))):
        return False
    if entry.get("origin") == "real" and license_name == _NC and not research_only:
        return False
    return True


def evaluate(records: list[dict], *, research_only: bool = False) -> dict:
    """Count honest independent geometry-acceptance, not end-to-end completion."""
    if not isinstance(records, list):
        raise TypeError("expected JSONL rows as a list")
    seen = set()
    accepted = 0
    rejected_data = 0
    failures = Counter()
    families = Counter()
    regions = Counter()
    sources = Counter()
    samples = Counter()
    for entry in records:
        if not _source_ok(entry, research_only=research_only):
            rejected_data += 1
            failures["INVALID_SOURCE_OR_LICENSE"] += 1
            continue
        case_id = entry["case_id"]
        if case_id in seen:
            rejected_data += 1
            failures["DUPLICATE_CASE_ID"] += 1
            continue
        seen.add(case_id)
        samples[entry["origin"]] += 1
        sources[entry["license"]] += 1
        try:
            value = audit(entry.get("site"))
            accepted += 1
            for storey in value["storeys"]:
                families[storey["shape"]["family"]] += 1
            country = value["jurisdiction"]["country"] or "unknown"
            regions[country] += 1
        except CurveError as exc:
            failures[exc.code] += 1
        except (TypeError, KeyError, ValueError) as exc:
            # Invalid inputs count as errors, not success. Keep user-supplied
            # data out of public exception/log output.
            failures["INVALID_CASE_STRUCTURE"] += 1
    valid_cases = sum(samples.values())
    return {
        "schema": "interior.realworld.coverage.v1",
        "records": len(records),
        "source_valid_records": valid_cases,
        "rejected_data_records": rejected_data,
        "geometry_accepted": accepted,
        "geometry_rejected": valid_cases - accepted,
        "geometry_acceptance_fraction": round(accepted / valid_cases, 6) if valid_cases else None,
        "complete_editable_3d_projects": 0,
        "complete_3d_acceptance_fraction": 0.0 if valid_cases else None,
        "shape_histogram_per_storey": dict(sorted(families.items())),
        "countries_with_geometry_acceptance": dict(sorted(regions.items())),
        "license_provenance": dict(sorted(sources.items())),
        "origin_counts": dict(sorted(samples.items())),
        "failure_codes": dict(sorted(failures.items())),
        "population_representativeness": "unknown; requires licensed, deduplicated region-stratified real data",
        "commercial_dataset_reuse": not bool(sources.get(_NC)),
        "production_approved": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Interior real-world geometry read-only coverage probe")
    parser.add_argument("--input", type=Path, required=True, help="source-labelled NDJSON")
    parser.add_argument("--output", type=Path, help="summary JSON file (optional)")
    parser.add_argument("--research-only", action="store_true",
                        help="allow CC-BY-NC source cases in research; never commercial output")
    args = parser.parse_args()
    with args.input.open(encoding="utf-8") as stream:
        raw = [json.loads(line) for line in stream if line.strip()]
    summary = evaluate(raw, research_only=args.research_only)
    data = json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
