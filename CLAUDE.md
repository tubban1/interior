# Interior — Claude workspace instructions

**Mandatory:** Read and follow [AGENTS.md](AGENTS.md), then
[docs/COMPONENT_FACTORY.md](docs/COMPONENT_FACTORY.md) and
[docs/SYNC_POLICY.md](docs/SYNC_POLICY.md) before any model production or source edit.

Claude, Codex and ChatGPT all share the same Windows Blender 5.2.3 production
entrypoint: `tools/component_factory/workflow.py`. Do not invent a Claude-only
asset pipeline. The original Windows task22 working tree is protected; use a
separate clean component worktree. Never mark a model published without a
real uploaded and browser-verified asset.

Nighttime Mac+Windows model production is controlled by `docs/NIGHT_FACTORY.md` and `tools/night_factory/worker.py`; do not launch competing Blender processes or change worker worktrees mid-run.
