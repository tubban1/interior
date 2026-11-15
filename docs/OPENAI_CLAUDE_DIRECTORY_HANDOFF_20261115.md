# Interior — OpenAI & Claude directory pre-submission handoff (2026-11-15)

**State: P0 repair merged and deployed to production; NOT published in OpenAI or Claude directories and NOT submitted.** Branding follow-up is tracked separately.

## Pinned engineering state

- Repository: `https://github.com/tubban1/interior`
- P0 merge: `3f2a46ba353d87b5430c4915291b25cd9eb2d090` (squash of PR #98), deployed READY to Vercel production on 2026-11-15
- Candidate branch: `fix/interior-directory-p0-20261115`
- Local worktree: `/Users/wahaha/interior-directory-p0-20261115`
- Production endpoint: `https://interior.world2.co/mcp` (health and readiness return 200 at the deployed commit)
- Canonical MCP server/listing name: `interior`
- Existing nine tool names are unchanged; no GLB production or catalog publication was carried out.
- Original `main` working tree's untracked ARE reports were not touched.
- Portable OpenAI ZIP, refreshed with owner-provided logo: `/private/tmp/interior-brand-assets-20261115/output/review/interior-openai-plugin-0.1.1.zip`
- ZIP SHA-256: `92fc61b118951e4c881f99f6f7cf8235d2b47c8eadaeb6f22ffb086bbcb7c329`
- Claude listing draft: `docs/CLAUDE_CONNECTOR_LISTING_DRAFT_20261115.md`

## What changed and why

1. Tool-facing MCP server instructions and nine descriptions now explicitly distinguish create/add/edit/remove/undo/delete, tell Agents to read current revision before writes and verify actual completion.
2. When `refine_design` is incorrectly invoked to add a new furniture item, it returns `needs_input`, `reason=use_add_furniture`, `suggested_tool=add_furniture`, with no draft mutation. It does not silently add/remove or collapse the distinct permission boundaries.
3. The existing `get_capabilities.workflow` compact field now distinguishes add versus edit, without increasing the startup payload beyond the stricter 1.4 KB budget.
4. Public Support page correctly says Viewer bearer links can remain valid up to 30 days, consistent with `cloud/view_access.py` and the Privacy Policy. Previously it incorrectly claimed about 15 minutes.
5. OpenAI candidate contract snapshot updated; 5 positive + 3 negative real-world review cases updated. Added static package verification to CI, preserving the original 9-tool and asset gates.
6. Added in-process MCP/ARE regressions for safe error redirection, Chinese/English intent, and no silent draft mutation.
7. Branding follow-up uses the owner-provided transparent mark for OpenAI logo/icon and website logo/favicon; serverInfo, OpenAI display name and Claude draft name are `interior`.

## Tests completed on the Mac candidate worktree

- 2026-11-15: full `python -m unittest discover -s tests -p test_*.py -q` **408/408 passed**. Original 13 anonymous MCP protocol tests, new safe redirect regression, original ARE P0 scenarios and compact-catalog 1.4 KB guards are all included.
- `tools/review/check_tool_contract.py` **PASS** — exactly nine matching tools and explicit annotation/schema snapshot.
- `tools/review/check_submission_package.py` **PASS** — 5 positive/3 negative package cases, legal URL shapes, icons, and package integrity.
- Static schema, production release guard, family index, parameter registry and parameter shards **PASS**.
- Production Vercel environment metadata confirms `INTERIOR_VIEW_SIGNING_KEY` is configured (value not read or printed). The signed-off live acceptance record is still missing, so `--submission-gate` remains **BLOCKED**. Do not check secrets into Git or fabricate the record.
- Production commit `3f2a46ba353d87b5430c4915291b25cd9eb2d090`: `/health` and `/ready` returned 200; `/health` reported revision `3f2a46ba353d` and 118 published assets.
- Codex MCP-client smoke test (not a substitute for ChatGPT or Claude): all nine tool actions were exercised on a disposable draft. Create/read/add/refine/remove/undo/get-scene/delete succeeded; furniture stayed unchanged during the finish edit; an invalid-key read was denied. An unmeasured photo request returned `concept`, `saved=false`; a required unavailable rug returned `needs_input`, `saved=false`. The disposable draft was deleted and no key or Viewer URL was recorded.

## Local verification commands (run these again before releasing)

```bash
cd /Users/wahaha/interior-directory-p0-20261115
python3.14 -m unittest discover -s tests -p "test_anonymous_mcp_protocol.py" -q
python3.14 -m unittest discover -s tests -p "test_are_user_value_regression.py" -q
python3.14 tools/review/check_tool_contract.py
python3.14 tools/review/check_submission_package.py
python3.14 -m unittest discover -s tests -p "test_*.py" -q
python3.14 tools/review/check_tool_contract.py --submission-gate
```

Use the repository's **3.14 environment with `cloud/requirements.txt` and `requirements-dev.txt` installed**; do not use macOS /usr/bin/python3 (3.9) to run MCP tests. The `--submission-gate` requires additional live/manual evidence and may intentionally return exit 2 until all prerequisites are satisfied.

## Submission blockers to resolve rather than guess

- **Review platform:** OpenAI publisher identity/organization must be verified. Confirm actual individual or legal entity, developer identity and permission to submit. Do not invent a corporate name.
- **Auth and private drafts:** Interior's anonymous per-draft `design_key` is an authorization capability returned through the agent. Confirm OpenAI and Anthropic reviewer policy acceptance for this design. Do not assume no-auth automatically proves safety; demonstrate unauthorized reads/deletes rejected and no keys in URLs/logs.
- **Security and privacy:** Verify public privacy/terms/support pages against actual retention, operator identity, data processing and global abuse controls. An application-level per-instance rate limiter is not global edge protection; configure/verify edge protection for public scale, confirm no sensitive logs.
- **OpenAI:** Package is `review_package/` (`plugin.json`, `mcp.json`, 256/1024 PNG icons, review cases). At deployed commit `3f2a46ba353d87b5430c4915291b25cd9eb2d090`, scan nine production tools, verify annotations/schema against reviewed snapshot, complete five positive and three negative cases with a real ChatGPT Agent, attach a reviewer-accessible walkthrough **video URL** (not yet provided), submit with genuine company and privacy details. Domain challenge/verification is portal-driven; never fabricate a token. Review portal may require additional changes. `review_package/README.md` tracks missing artifacts.
- **Claude:** Use `https://claude.ai/directory/manage` and choose MCP connector. Test every operation in Claude as a custom connector (not just a local tool caller). Provide documentation/privacy/support/icon/company contact; if the `get_scene` MCP App card is included in listing, prepare **3–5 genuine response-only PNG screenshots at least 1000 px wide** with corresponding prompts. These were not generated or verified in this branch.
- **Asset / layout limitations:** 116 production GLB tiers at prior live review are not evidence of full furniture coverage. User-required unavailable rugs must return `needs_input`, not `ready`. Never claim photo upload or construction-certified measurements.
- **ARE:** Full 39-item maturity certification is a separate program, not synonymous with OpenAI/Claude directory acceptance. Do not falsify L1–L4 certification or a Benchmark run id.

## Codex publishing order (only after user initiates release)

1. Review the branch diff and confirm no unrelated file changes. Run full CI and exact 9-tool snapshots; inspect schema output. Follow repository workflow for PR, merge, and worktree clean-up, and protect other live branches.
2. Deploy intended commit; check Vercel READY, production SHA and `/health`, `/ready`, `/mcp` initialize and tools/list. Back up or document rollback before exposure. Check live privacy/terms/support URLs.
3. Run staged safe E2E with disposable drafts only: create tea room; add one wooden chair; verify all previous furniture transforms unchanged; change room finish; remove/undo; get_scene; delete; unauthorized key; missing mandatory rug; unmeasured photo clarification. Record positive and negative outcomes without logging design keys.
4. Test **Agent-chosen** tools independently from ChatGPT and Claude. Note tool mistakes, retries, latency, scene UI and real render findings. If either cannot complete, do not mark submitted-ready.
5. Capture public reviewer video and Claude MCP App screenshots (if applicable). Verify publisher legal details, privacy, support, authentications and traffic protections.
6. Upload ZIP / submit OpenAI review and submit Claude connector listing through official portals. Record portal receipts, timestamps, review IDs or statuses, and resulting tool/schema SHA. **Do not claim submission before receiving actual portal confirmation.**

## Official sources verified 2026-11-15

- OpenAI submission and 5+3 cases: https://developers.openai.com/plugins/deploy/submission
- OpenAI tool and security guidelines: https://developers.openai.com/plugins/plugin-guidelines
- Anthropic connector preflight / screenshots / launch: https://claude.com/docs/connectors/building/submission
- Anthropic Software Directory Policy: https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy

## Completion definition

**Engineering P0 candidate ready** only when local full test suite passes, nine-tool snapshot is pinned and test cases are accurate. **Submit-ready** only when platform-specific identity, safety, screenshot/video and real ChatGPT/Claude runs are proven. **Published** only after official portal success and release action.
