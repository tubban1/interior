# Agent-first Interior product and canonical MCP

Canonical Streamable HTTP endpoint: https://interior.world2.co/mcp
No legacy /anonymous/mcp or tunnel compatibility.

No Authorization: anonymous, 256-bit design key returned once. Read/edit/
delete need key and ID, never just a design ID. OAuth Authorization: strict
issuer/audience/signature/scope checks; invalid headers never downgrade to
anonymous. Owners cannot cross-read. Tool discovery announces alternatives;
native ChatGPT OAuth UI requires independent real-client verification.
Viewer URLs grant short-lived read-only access, not edit permission.

Agent interprets photos or floor plans itself and submits structured
purpose/style/mood/palette/capacity/must_have/avoid/evidence_summary/
measurement_status. Interior never fetches external image URLs or invents
physical measurements from images.

Stages: concept means no dimension and saved=false (no 3D ID); shell is
explicitly empty measured geometry, never complete interior; partial means
published assets present but unmet_requirements remain; furnished requires
all user-specified family roles plus passed geometric constraints.
Tea rooms inherit dining layout roles, capacity constrains seating and the
solver never silently drops required items to claim success.

refine_design can send a bounded list of structured operations in one
transaction, guarded by expected_revision and no-unrelated-movement tests.
Native UI distinguishes shell/partial/furnished and links a separate real
3D Viewer, not a fake Blender output.

Whole-home ontology already completed in
docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md, catalog/home_parameter_ontology.v1.json,
catalog/home_parameter_profiles.v1.json,
catalog/parametric_extensions.v1.json, tools/household_param_system.py.
No duplicate parameter system. No GLB export MCP tools.
Release quality gates: docs/ASSET_RELEASE_PIPELINE_V1.md.
