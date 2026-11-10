#!/usr/bin/env python3
"""Validate Interior core JSON Schema files with jsonschema (dev/CI only)."""
from pathlib import Path
import json
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
files = sorted((ROOT / "schema").glob("*.v1.json"))
if not files:
    raise SystemExit("No versioned core Schemas found")
for path in files:
    Draft202012Validator.check_schema(json.loads(path.read_text(encoding="utf-8-sig")))
    print(f"SCHEMA_OK {path.name}")
print(f"SCHEMAS_VALIDATED={len(files)}")
