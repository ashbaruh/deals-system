# Audio advisor (Dealim Audio)

Neutral audio tool in English and Spanish, its catalogue, its videos and its distribution. Built 28.12.2026 from Ash's brief.

| Part | File |
|---|---|
| Rules (verdicts, no AI, no commission) | `engine.js`, tests in `tests/engine.test.js` |
| Texts EN/ES | `i18n.js`, `topics.py` (help pages), `scripts.py` (videos) |
| Screens | `app.js`; pages and routes in `webgen/gear_pages.py` |
| Catalogue | `catalog.json` (value, unit, condition, source, date per field), `validate.py` |
| Upkeep | `update.py`, saved versions in `versions/`, `CHANGELOG.md`, `quarantine.json` |
| Videos and cards | `studio.py`, `auto.py` (next pair without a person), `check_media.py`, output in `gear_media/` |
| Distribution | `targets.json` (status, reason, switch per target), `publish.py`, `ledger.json`, `report.json` |
| Cloud | `.github/workflows/gear.yml` (Tuesdays 16:37 UTC) |

Kept outside `data/` because the Deals run rewrites that folder.

## Rules
- Gear without income is eligible. No buy links and no commission field in the advisor. A deals block would be a separate module; it is not built into any page and stays off until Ash decides.
- No value without a source. Conflicts are kept side by side (`alt`), never averaged. PB-2000 / PB-2000 Pro and SV-237MK / MKII are separate records.
- Makers whose terms forbid automated reading are not imported: Klipsch, Onkyo, Q Acoustics, REL, Fosi's own site, WiiM.
- Owner reviews: no source allows a summary, so the pages say there is not enough information.
- Counting: `/ev/<lang>-<route>-<start|done|better|share|shared>` and `/ev/miss-<brand>` are empty pages; one view = one event in Cloudflare Web Analytics. No cookie, no id, no names of typed models.

## Restore
- Catalogue: `python -m gear.update restore 2026-12-28` (names in `gear/versions/`), then commit.
- Whole tool: `git revert <commit>`; the old cable finder is untouched in `webgen/audio_setup.py`.
- Take the advisor off the site and keep the finder: in `webgen/build.py` set `adv = False`.
- Stop one channel: `"on": false` in `gear/targets.json`.

## Connect a target (one time)
Put the names listed under `env` in GitHub > Settings > Secrets, set `"on": true`, `"status": "active"`, start the workflow with task `publish`, read `gear/report.json`.

## Check
`node gear/tests/engine.test.js`, `python -m gear.validate`, `python -m gear.publish drill`, `python -m gear.update test`, `python -m tools.user_check` (step `advisor`).
