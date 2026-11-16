# Interior Stage 5: twelve independently reviewed assets (127–138), 2026-11-16

Production goes from 126 to 138 published assets.

## What was reused (not repeated)

- **Stage 0–3 Ready packs.** Built on Windows from `ca4d86b` (beanbag/round from `0eac2d7`):
  - Blender 5.2.3 build and re-import;
  - parameter sweep with zero error cases;
  - independent vision review (`vision:anthropic/claude-sonnet-5-5`, separate instance given only renders and tech facts);
  - rights source-blob record.
- **Stage 4 staging.**
  - Uploaded once through the short-lived exact-SHA ingress (PR #116).
  - The remote SHA matched in every receipt.
  - The ingress was then closed: an authenticated replay returns HTTP 410.
  - No GLB was uploaded again for this release.

## Gates added in this release

- A fresh Windows HTTPS GET of each immutable Blob URL. SHA-256 and byte count match.
- Real headless Chrome WebGL2 against the remote URL, in two viewports:
  - 1000×760 desktop;
  - 390×844 touch-emulated mobile (1 touch point; not a physical phone).
- An amended Stage-3 packet that pins the item metadata, the parameter sweep, and the desktop and mobile captures.
- A seven-gate admission for each asset under `docs/asset-admissions/<family>/<form>/1.0.0-<sha8>-*`:
  - geometry, visual, rights, studio, devices, staging, rollback;
  - every proof is hash-pinned.
  - The rollback proof reuses the genuine 2026-11-14 alias rollback test, as for assets 119–126.
- The official `tools/production/publish_ready.py --publish` run, then `tools/onboard_model.py audit-asset --apply`, for each asset.

## Assets

| Form | GLB SHA-256 (first 12) |
|---|---|
| armchair/lounge | 82f30be97877 |
| beanbag/round | b48689214921 |
| board_game_table/rect | 63a682ff9dc8 |
| books/row | 23f7c9ad3ead |
| cake/round_single | 2a2cbeb4fc43 |
| cooktop/electric | cdeb3f53b683 |
| cushion/round | 5c198c9d8027 |
| document_tray/desktop | e1d3da02ef76 |
| lamp/table_ceramic | 009d5520536d |
| ottoman/round | 748e51caa8c3 |
| rug/rect | 8837031854ce |
| rug/runner | 75ef7fdf9792 |

Binaries stay in Blob storage and are not committed to Git. The rights record is a source-fact record, not a legal guarantee.
