# Interior Cloud MCP / Vercel backend (Mac owner)

Runtime API, Vercel routing, authentication/anonymous draft persistence, deterministic scene compilation, and Studio asset delivery belong here. The browser 3D Studio **source** is planned for `web/studio/`, and published model metadata for `assets/manifests/`.

Current state: task22 cloud implementation under this path is still uncommitted on Windows. This README is an architectural marker, **not** a deployed cloud implementation. Do not overwrite, relocate, or assume task22 was completed by the directory setup.

Cloud request path must not shell out to Windows Blender. No Agent-facing GLB export/download tools. Final Agent-facing scene action: `get_scene`. Changes to live `interior.world2.co` routing require separate tests; never alter Bloomroom or world2.co unrelated records.
