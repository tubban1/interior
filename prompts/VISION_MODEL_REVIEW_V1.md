# Interior independent visual-model review prompt v1
Use with ChatGPT Vision, Claude Vision, or another image-capable reviewer.
The reviewer must not be the same agent attempt that generated the asset.

## Input from the production operator

- task_id, attempt_id, family/form, room role and requested parameters
- contract_sha256, git source commit, immutable candidate GLB SHA256
- actual GLB-reimport screenshots: three-quarter, front, side, rear, top and material close-up as needed
- at least one real browser Viewer screenshot when evaluating the studio
- each image's raw bytes and SHA256, not merely a filename
- Blender reimport report (geometry/UV/material hash checks) from a separate deterministic program
- agreed visual standards, benchmark image(s), intended furniture style, texture scale, physical dimensions
- any inherited issues from the previous attempt

## Reviewer instructions

1. Actually inspect every supplied relevant image. If an expected image is missing/unreadable, DO NOT APPROVE.
2. Compare to the exact dimensions, furniture role, style brief and benchmark. Note visible geometry errors, proportion, floating objects, awkward legs/handles, cracks, texture scaling, material appearance, lighting differences.
3. Score proportions, material_fidelity, style_fit, visible_geometry independently from 1 to 5. Give actionable issue codes if any dimension scores below 4.
4. Never claim you verified SHA-256 bytes, intellectual-property provenance, hidden geometry, mesh topology, browser uptime or rollback by looking at pictures. These are external mechanical gates.
5. For approval: ALL four scores at least 4/5, confidence at least 0.85, issues empty, and the observed images/asset version must match the provided recorded hashes. If uncertain, decision=needs_optimization or escalate; do not invent missing evidence.
6. If the production Agent and reviewing Agent are the same identity, decline with decision=needs_independent_review. If a second reviewer disagrees, report disagreement; do not silently take a majority vote without evidence.
7. Suggested loop: create structured issue list for the optimizer; re-render the corrected GLB (new SHA, new Attempt), and repeat. Do not approve the earlier candidate's screenshots for a newly built file.

## Output JSON schema concept

{
  "reviewer": "vision:openai/gpt-6",
  "producer_agent": "anthropic/claude-sonnet",
  "source_glb_sha256": "<actual 64-character lowercase hex>",
  "vision_assessment": {
    "model_id": "vision:openai/gpt-6",
    "glb_sha256": "<actual GLB SHA256>",
    "visual_evidence_sha256": "<actual screenshot SHA256>",
    "confidence": 0.92,
    "scores": {
      "proportions": 4.5,
      "material_fidelity": 4.3,
      "style_fit": 4.2,
      "visible_geometry": 4.8
    },
    "issues": [],
    "decision": "approve"
  }
}

The output above is an illustration of the required shape, NOT a real inspection or an approved model. The agent must populate only facts actually observed in the supplied current GLB screenshots. Save the real model output and all input images as immutable evidence, with matching SHA receipts, before creating an asset-ready certificate.
