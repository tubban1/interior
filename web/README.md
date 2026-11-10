# Interior Browser Studio (Mac owner)

This directory is the **intended source home** for the browser 3D Studio (application, state, scene renderer, UI tests). The Vercel runtime and MCP API live under `cloud/`; domain remains `interior.world2.co`.

**Important transition (task22):** Windows currently has uncommitted Studio files at `cloud/public/studio.html`, `cloud/public/studio.js`, and `cloud/public/studio.css`. These files are NOT copied or moved until task22 passes its own acceptance and is committed. Do not create another competing Studio implementation in this directory.

Post-task22 move contract:
1. Commit task22's exact functional baseline and run web/MCP smoke tests.
2. Move Studio sources to `web/studio/`, adapting build and Vercel routing through an explicit build step or source mapping; preserve the existing public URLs.
3. Keep any compiled static output within `cloud/public/` or deploy artifact, never as the sole source of truth.
4. Run Mac browser smoke + Windows asset preview checks and compare before/after routes; merge through PR.

Do not add a GLB download or export endpoint. Internal GLB fetches by the renderer are allowed and use pre-baked, approved, versioned assets only. The Agent-facing workflow ends with `get_scene`.
