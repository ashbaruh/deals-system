# Audio advisor (Dealim Audio)

Neutral audio tool in English and Spanish, its catalogue, its videos and its distribution. Built 28.12.2026 from Ash's brief.

| Part | File |
|---|---|
| Rules (verdicts, no AI, no commission) | `engine.js`, tests in `tests/engine.test.js`, visitors in `tests/acceptance.js` (45 scenarios, `... table` prints the answers) |
| Texts EN/ES | `i18n.js`, `topics.py` (help pages), `scripts.py` (videos) |
| Screens | `app.js`; pages and routes in `webgen/gear_pages.py` |
| Catalogue | `catalog.json` (value, unit, condition, source, date per field), `validate.py` |
| Single facts | `facts.py` + one text file per round in `facts/` (page read, value, condition) |
| Outside measurements and reviews | `reviews.json`: name, kind, address, date. Nothing else |
| Upkeep | `update.py`, saved versions in `versions/`, `CHANGELOG.md`, `quarantine.json` |
| Videos and cards | `studio.py`, `auto.py` (next pair without a person), `check_media.py`, output in `gear_media/` |
| Distribution | `targets.json` (status, reason, switch per target), `publish.py`, `ledger.json`, `report.json` |
| Cloud | `.github/workflows/gear.yml` (Tuesdays 16:37 UTC) |

Kept outside `data/` because the Deals run rewrites that folder.

## Rules
- Gear without income is eligible. No buy links and no commission field in the advisor. A deals block would be a separate module; it is not built into any page and stays off until Ash decides.
- No value without a source. Conflicts are kept side by side (`alt`), never averaged. PB-2000 / PB-2000 Pro and SV-237MK / MKII are separate records.
- **Sources.** Allowed: a maker's or shop's page whose terms do not ban automated reading or reuse (read the terms before the first page of a site). Not read, terms ban it: klipsch.com, onkyo.com, qacoustics.com, rel.net, fosiaudio.com, wiimhome.com, bowerswilkins.com, revelspeakers.com, tannoy.com, edifier.com, powersoundaudio.com, doukaudio.com, minidsp.com, neumann.com (text and data mining reserved), audiophonics.fr and supersonido.es (reproduction forbidden). Their models come only from shops that allow it: petertyson.co.uk, audioaffair.co.uk (it may show a bot check: then stop), soundimports.eu. A refusal is recorded in `coverage.json` (`why`), never worked around.
- **robots.txt.** Every program obeys it (`update.allowed`), and never opens `/catalogsearch/` (both UK shops forbid it to robots; the 28.12 import used such addresses by mistake). Pages are read one at a time. A bulk read of product pages in the cloud was refused on 29.12 and is not to be tried another way.
- **Mains (29.12.2026, after a 120 V receiver was recommended in Spain).** The country is asked, never taken from language or currency. `mains`: `uni` any mains, `sel` selector, `reg` regional versions, `120`, `230`; `psu`: external. Facts from a manual or label only. `mains_no`, unknown mains, a version for another voltage and, in Japan and Brazil, single-voltage units are never recommended. Without a country a 120 V-only unit is never recommended. Do not loosen this to get more answers.
- **Price kinds.** typed by the visitor / shop in the visitor's country / shop elsewhere in the same currency / converted estimate / launch price / none. A conversion is never called a local price and never "within budget" without a warning.
- **Three roles.** balanced, value, future (or "other"); fewer when nothing fits, with the reason. Up to 85% of the budget is used among equals. The amplifier may not cost more than twice the speakers without losing points (rule of thumb).
- **Room.** open side, furnishing, size and distance only widen or move an estimate. No text may say the room was measured.
- **Confidence** = how many of the facts the rules want are on file and from where. It is not a promise about the sound.
- **Reviews.** Link only: Spinorama, Audio Science Review and Erin's data are CC BY-NC-SA (no commercial use), magazines reserve their rights. No score, number or sentence is copied; the engine never reads the links.
- **Prices.** `price` USD, `price_eu` EUR, `price_uk` GBP; each has unit (pair/each), market, source and date. The engine takes the visitor's own currency first; another country's price is converted (`data/fx.json`), marked "estimate" and ranks lower. A price typed by the visitor belongs to that currency and stays on the device. No price: no package, a box to type one, and the compatibility check works as usual.
- **Kinds.** `kind` on a record: `power` (power amplifier), `pre` (preamplifier), `proc` (processor, `amps` 0). They are never put into a package and always get the "needs one more unit" answer. `one: true` = a single box, never doubled.
- **Identified, ready, recommended** are three things: a record alone = identified; `validate.ready()` = enough facts for the rules; a package also needs a dated price for every part.
- **Coverage** (full / partial / missing) is computed by `validate.brands()` on every build and shown on the catalogue page. `coverage.json` holds only the wanted brands, the reason for a gap and the brands we count requests for. No target in models; about 110 brands is the working target.
- Owner reviews: no source allows a summary, so the pages say there is not enough information.
- Two-monthly round: the cloud run only reports (`update_report.json`: gone, changed, contradictions, old prices, dead review links). It cannot read meaning or find new models; that is the AI review in Ash's existing plan (TASKS.md, audio-advisor). No paid API.
- Counting: `/ev/<lang>-<route>-<start|done|better|share|shared>` `/ev/miss-<brand>` (no record of that brand) and `/ev/gap-<brand>` (brand known, model not) are empty pages; one view = one event in Cloudflare Web Analytics. No cookie, no id, no typed text: only a brand from our own list, or `miss-other`.

## Restore
- Catalogue: `python -m gear.update restore 2026-12-28` = the 350 models before the big import (names in `gear/versions/`), then commit.
- Whole tool: `git revert <commit>`; the old cable finder is untouched in `webgen/audio_setup.py`.
- Take the advisor off the site and keep the finder: in `webgen/build.py` set `adv = False`.
- Stop one channel: `"on": false` in `gear/targets.json`.

## Connect a target (one time)
Put the names listed under `env` in GitHub > Settings > Secrets, set `"on": true`, `"status": "active"`, start the workflow with task `publish`, read `gear/report.json`.

## Check
`node gear/tests/engine.test.js`, `node gear/tests/acceptance.js`, `python -m gear.validate`, `python -m gear.publish drill`, `python -m gear.update test`, `python -m tools.user_check` (step `advisor`).
