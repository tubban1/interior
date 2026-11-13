"""Independent visual-model QA admission contract.

A model can judge appearance, not ownership, remote SHA, or browser uptime.
Those remain separate deterministic release gates.
"""
from __future__ import annotations

import re

SHA = re.compile(r"^[0-9a-f]{64}$")
VISION_ID = re.compile(r"^vision:[A-Za-z0-9_.:/-]{4,120}$")
HUMAN_ID = re.compile(r"^human:[A-Za-z0-9_.:@/-]{4,120}$")
SYSTEM_ID = re.compile(r"^system:[A-Za-z0-9_.:/-]{4,120}$")
SCORES = ("proportions", "material_fidelity", "style_fit", "visible_geometry")


class VisualReviewError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise VisualReviewError(message)


def kind(reviewer):
    if isinstance(reviewer, str):
        if VISION_ID.fullmatch(reviewer):
            return "vision"
        if HUMAN_ID.fullmatch(reviewer):
            return "human"
        if SYSTEM_ID.fullmatch(reviewer):
            return "system"
    return "unknown"


def validate_review(review: dict, sha256: str, visual_proof_hashes=()):
    """Validate identity, independent vision assessment and exact evidence.

    Human reviewer receipts remain permitted as exceptional escalation.
    Visual approvals must be by a real, named model, not string 'AI passed'.
    Returns a kind string; does NOT claim the model was really invoked.
    Caller must anchor actual signed/hash-pinned evidence to this receipt.
    """
    require(isinstance(review, dict), "Visual review must be an object")
    reviewer = review.get("reviewer")
    rkind = kind(reviewer)
    require(rkind in ("human", "vision"), "Named human reviewer or vision model required")
    require(isinstance(sha256, str) and SHA.fullmatch(sha256),
            "Expected immutable GLB SHA256")

    if rkind == "human":
        return rkind

    creator = review.get("producer_agent")
    require(isinstance(creator, str) and 4 <= len(creator) <= 150
            and creator != reviewer, "Vision reviewer must be independent of producer")
    assessment = review.get("vision_assessment")
    require(isinstance(assessment, dict), "Vision reviewer must supply structured assessment")
    require(assessment.get("model_id") == reviewer, "Review model identity mismatch")
    require(assessment.get("glb_sha256") == sha256, "Visual review bound to wrong GLB SHA")
    require(assessment.get("decision") == "approve", "Vision reviewer did not approve")
    confidence = assessment.get("confidence")
    require(type(confidence) in (int, float) and 0.85 <= confidence <= 1,
            "Vision reviewer confidence below 0.85")
    scores = assessment.get("scores")
    require(isinstance(scores, dict) and set(scores) == set(SCORES),
            "Four explicit vision scores required")
    require(all(type(scores[s]) in (int, float) and 4 <= scores[s] <= 5
                for s in SCORES), "Visual scores must all be at least 4/5")
    require(assessment.get("issues") == [], "Unresolved visual issues require optimization")
    image_hash = assessment.get("visual_evidence_sha256")
    require(isinstance(image_hash, str) and SHA.fullmatch(image_hash),
            "Exact visual image evidence SHA missing")
    require(bool(visual_proof_hashes),
            "An actual visual screenshot proof must be supplied")
    require(image_hash in visual_proof_hashes,
            "Visual assessment does not match committed image proof")
    return rkind
