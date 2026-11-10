# Repository integration

`workflows/verify.yml` checks portable Python tests, scene regressions, manifest integrity and structural ownership on pull requests (Linux and Windows runners). Host-specific Blender rendering and browser smoke remain separate acceptance gates.

PR-only integration policy: `main` is stable, `mac/*` for API/schema/Studio and `win/component-*` for asset/component deliveries; active Windows task22 is isolated. Branch protection or GitHub ruleset must additionally be enabled by a repository administrator to *enforce* PR-only merges at GitHub level; local checks/CI do not by themselves prevent administrators directly pushing to main.
**Current account constraint:** GitHub API returned 403 for private repository Rulesets (requires Pro or public repository). Repository stays private. Install `.githooks/pre-push` using `python tools/install_hooks.py install` on each host; this guards direct `main` pushes locally but is bypassable and not equivalent to server branch protection.
