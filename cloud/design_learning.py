"""Internal, privacy-minimized design observations. Not a public MCP tool.

Each observed event is tied to a private owner-authorized draft by a database
foreign key. No freeform user text, account identifier, raw geometry or images
are copied into the analytics payload. No automatic shared-policy learning.
"""
from __future__ import annotations

KINDS = frozenset({
    "design_created", "furniture_added", "furniture_refined",
    "furniture_removed", "design_undone",
})


def classify_mutation(old: dict, new: dict, *, undone: bool = False) -> str:
    if undone:
        return "design_undone"
    previous = (old.get("data") or {}).get("items") or []
    current = (new.get("data") or {}).get("items") or []
    if len(current) > len(previous):
        return "furniture_added"
    if len(current) < len(previous):
        return "furniture_removed"
    return "furniture_refined"


def observation(row: dict) -> dict:
    """Versioned objective diagnostics only, not a subjective quality label."""
    data = row.get("data") or {}
    validation = row.get("validation") or {}
    errors = validation.get("errors") or []
    warnings = validation.get("warnings") or []
    items = data.get("items") or []
    return {
        "schema_version": 1,
        "item_count": len(items) if isinstance(items, list) else 0,
        "constraint_error_count": len(errors) if isinstance(errors, list) else 0,
        "constraint_warning_count": len(warnings) if isinstance(warnings, list) else 0,
        "constraints_passed": validation.get("ok") is True and not errors,
    }


def evaluation_gate(baseline: dict, candidate: dict, *, minimum_cases: int = 15) -> dict:
    """Frozen-case non-regression gate; does NOT approve global policy rollout.

    Valid cases must remain error-free. Negative cases must continue detecting
    their designated error, otherwise a broken validator looks like improvement.
    """
    def lookup(value):
        rows = value.get("cases")
        if not isinstance(rows, list):
            raise ValueError("Missing benchmark cases")
        out = {}
        for row in rows:
            key = row.get("case_id")
            if not isinstance(key, str) or not key or key in out:
                raise ValueError("Invalid or duplicate case_id")
            if not isinstance(row.get("sha256"), str) or len(row["sha256"]) != 64:
                raise ValueError("Fixture SHA-256 required")
            if type(row.get("expected_valid")) is not bool:
                raise ValueError("Expected case type required")
            if not isinstance(row.get("observed_codes"), list):
                raise ValueError("Observed validation codes required")
            for metric in ("errors", "warnings"):
                if type(row.get(metric)) is not int or row[metric] < 0:
                    raise ValueError("Invalid validation counts")
            if row["expected_valid"] and row.get("required_code") is not None:
                raise ValueError("Valid case must not require a rejection code")
            if not row["expected_valid"] and not isinstance(row.get("required_code"), str):
                raise ValueError("Negative case requires exact error code")
            out[key] = row
        return out

    a, b = lookup(baseline), lookup(candidate)
    if a.keys() != b.keys():
        raise ValueError("Case IDs must match exactly")
    for key in a:
        for invariant in ("sha256", "expected_valid", "required_code"):
            if a[key].get(invariant) != b[key].get(invariant):
                raise ValueError("Benchmark fixture or expectation changed")
    if len(a) < minimum_cases:
        return {"eligible_for_review": False, "reason": "INSUFFICIENT_CASES",
                "case_count": len(a), "auto_publish": False}
    regressions, improvements = [], []
    for key in sorted(a):
        old, new = a[key], b[key]
        if new["expected_valid"]:
            old_pass = old["errors"] == 0
            new_pass = new["errors"] == 0
            regression = not new_pass or (old_pass and new["warnings"] > old["warnings"])
            improvement = (not old_pass and new_pass) or (
                new_pass and new["warnings"] < old["warnings"])
        else:
            required = new["required_code"]
            old_pass = required in old["observed_codes"]
            new_pass = required in new["observed_codes"]
            regression = not new_pass
            improvement = not old_pass and new_pass
        if regression:
            regressions.append(key)
        elif improvement:
            improvements.append(key)
    return {
        "eligible_for_review": not regressions and bool(improvements),
        "reason": "REGRESSION" if regressions else (
            "READY_FOR_HUMAN_REVIEW" if improvements else "NO_MEASURABLE_IMPROVEMENT"),
        "case_count": len(a),
        "regressions": regressions,
        "improvements": improvements,
        "auto_publish": False,
    }
