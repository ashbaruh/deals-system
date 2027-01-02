# Audio advisor (Dealim Audio)

Neutral audio tool in English and Spanish, its catalogue, its videos and its distribution. Built 28.12.2026 from Ash's brief.

| Part | File |
|---|---|
| Rules (verdicts, no AI, no commission) | `engine.js`, tests in `tests/engine.test.js`, visitors in `tests/acceptance.js` (112 scenarios, `... table` prints the answers) |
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
- Gear without income is eligible. No buy links and no commission field in the advisor. One exception (Ash, 2.1.2027): `deals()` in app.js puts a single line below the answer, outside every recommendation, to `/<lang>/niche/audio.html?slot=advisor`, marked as affiliate; build, amp, check and compare only, never inside a frame. Clicks: `/ev/<lang>-<route>-deals`.
- No value without a source. Conflicts are kept side by side (`alt`), never averaged. PB-2000 / PB-2000 Pro and SV-237MK / MKII are separate records.
- **Sources.** Allowed: a maker's or shop's page whose terms do not ban automated reading or reuse (read the terms before the first page of a site). Not read, terms ban it: klipsch.com, onkyo.com, qacoustics.com, rel.net, fosiaudio.com, wiimhome.com, bowerswilkins.com, revelspeakers.com, tannoy.com, edifier.com, powersoundaudio.com, doukaudio.com, minidsp.com, neumann.com (text and data mining reserved), audiophonics.fr and supersonido.es (reproduction forbidden), and since 1.1.2027 teufel.de, omegaloudspeakers.com, perreaux.com, hifitest.de and bestofhighend.com (copying or non-personal use forbidden). Their models come only from shops that allow it: petertyson.co.uk, audioaffair.co.uk (it may show a bot check: then stop), soundimports.eu. A refusal is recorded in `coverage.json` (`why`), never worked around.
- **robots.txt.** Every program obeys it (`update.allowed`), and never opens `/catalogsearch/` (both UK shops forbid it to robots; the 28.12 import used such addresses by mistake). Pages are read one at a time. A bulk read of product pages in the cloud was refused on 29.12 and is not to be tried another way.
- **Mains (29.12.2026, after a 120 V receiver was recommended in Spain).** The country is asked, never taken from language or currency. `mains`: `uni` any mains, `sel` selector, `reg` regional versions, `120`, `230`; `psu`: external. Facts from a manual or label only. `mains_no`, a version for another voltage and, in Japan and Brazil, single-voltage units are never recommended. Without a country a 120 V-only unit is never recommended. Since the second brief of 29.12 an unverified voltage is allowed with a short note, four points less and never "high" confidence; a shop in the country is a hint, not a proof (`mains_home` is conditional).
- **Price kinds.** typed by the visitor / shop in the visitor's country / shop elsewhere in the same currency / converted estimate / launch price / none. A conversion is never called a local price and never "within budget" without a warning.
- **Missing figures, ties and what is not compared (Ash, 1.1.2027, after a real user: Harbeth Monitor 40.5 XD2 with $10,000).** A missing figure is never an advantage and never refuses an amplifier by itself: without a figure for a low load the match counts as the cautious case (`lowGap`, `grip` = 0). Speakers labelled between 4 and 8 ohm without a published minimum use the amplifier's 4 ohm figure too. Power without a distortion figure lowers the confidence (`cf_cond`), not the score. Less than three points apart (`TIE`) is shown as a tie. Price and brand name are no measure of quality, and the budget is a ceiling. Noise, distortion and sound are not ranked until sources give comparable figures. `ampw` may be `[35, null]` when the maker only says "from 35 W".
- **Match and priorities (second brief of 29.12.2026).** Hard limits first (mains, sockets, load, hard budget, locks, filters): what fails gets no score. Then eight components, each 0–1 from stored facts and answers: need, tech, room, value, taste, reviews, grow, easy. `TRACKS` in `engine.js` holds the weights; a second priority mixes 70/30; Pro sliders (`wt`) replace them.

| Priority | tech | need | taste | room | value | grow | easy |
|---|---|---|---|---|---|---|---|
| balanced (default) | 55 | 14 | 6 | 15 | 10 | 0 | 0 |
| value | 45 | 15 | 4 | 11 | 25 | 0 | 0 |
| sound | 65 | 10 | 8 | 14 | 3 | 0 | 0 |
| cinema | 45 | 28 | 4 | 16 | 7 | 0 | 0 |
| future | 45 | 14 | 3 | 10 | 6 | 22 | 0 |
| simple | 35 | 15 | 3 | 10 | 7 | 0 | 30 |
| personal | 42 | 12 | 27 | 12 | 7 | 0 | 0 |

  - A component without data (reviews always, taste and room when not answered) is `null`: the weight of taste goes to the needs (`shares()`), any other to the rest. Inside `tech`, an unpublished bass, loudness or calibration figure counts as middling (.45): leaving it out made the least documented product win.
  - Price counts only in `value`, and only downwards. A 10% difference moves the match by about two points. Never add a bonus for price, brand or income. An amplifier dearer than twice the speakers loses in `value` (rule of thumb).
  - No tone data exists. "Warm", "bright", "detail", "natural", "separation" never pick a brand or model: they lead to adjustable tone, to free advice, or to a sentence that we could not use the wish. Genres are not asked for the same reason.
  - `thin()` drops products that at least five others beat on every known point, for speed. `tweak()` = the one-press changes; it keeps locks, limits and as many parts as it can, and `diff()` says what improves and what is given up, only from figures on file.
  - A link holds answers, priorities, weights, filters, the system itself (`sy`), locks (`lk`) and owned parts (`hv`). Typed prices and typed-in models stay on the device and are not in the link.
- **Third brief, 29.12.2026.** Simple first: three questions and one button, every extra folded. Keep it so; the browser test fails when anything is open for a first visitor.
  - *Current system* (`rig`): parts with role, number, model or none, owned, keep. Address `rg=role_number_model_flags~…` (n = not bought yet, r = may be replaced), kind `rk`. One copy per device (`localStorage ga_home`), used by all five tools; opening someone's link never overwrites it. Names typed by hand stay on the device.
  - The number of speakers never decides the roles: the assumed roles are written out and can be changed.
  - `bassCmp()` is the only place that compares two bass figures. Same stated tolerance and same place of measuring, or a gap of 1.5 times ("probably"), or no claim. Comparison, reasons and change buttons all use it.
  - `partsWhy()` / `partsCon()` write explanations from the parts present. `losses()` + `trade`: a change that would remove the centre, surrounds, heights, sub or the cinema itself is shown first and waits for a yes. `proven()`: an owned part is replaced only for a gain that can be shown.
  - `fork`: places at the sides unknown = 3.1 and a conditional 5.1 side by side. `step`: heights or a second sub, offered below the answer, never as the answer because the budget allows it.
  - `advise()`: one question, one answer (yes / one condition / no / one missing fact), then keep, free, add, replace, cost of the addition only, expected gain and confidence. A high satisfaction score or a loved trait stops a purchase.
  - `subsCheck()`: `subs` = sockets, `subout` = `own` or `same` signal (from the manual; missing = said so). Louder, deeper and evener are three different answers. `rear` on a soundbar = speakers that must stand behind the seat.
  - Counting: also `rig` on every route, `fork` and `trade` on build.
- **The technical match (31.12.2026, Ash: accuracy before price and before the number of answers).** `drive(amp, speakers, distance, loudness, room, n)` is the ONLY judge of an amplifier with a group of speakers. Every route, `matchBox()`, `fitRig()` and the embedded calculators call it; a second rule anywhere else is a fault. It returns `fit: {score, block, fail, short, codes, why}`.
  - Order: load (`loadCheck`), power window, loudness with reserve. `fit.block` = no recommendation, whatever the price. `fail` = proven by a maker's limit or clearly (under 80%) below the speaker maker's advised power; otherwise "not proven".
  - Load: `lowestLoad()` = the maker's stated limit (`minload`), else the lowest published rating (`w2`, `w4`, `w6`, `w8`). Five separate facts (31.12.2026): nominal match (`z_low_min`, `z_low_ok`), a stated limit (`load_no_nom` = the only proven electrical mismatch), power into 4 ohm (`pow4`, `pow4_unk`), dips (`z_low_cov` = the minimum is not below the rating; `load_dip` = clearly below; `load_hard` = deep and nothing known under 6 or 8 ohm, so not proven and not suggested, but not ruled out), and phase or current (`cf_dip`). The 80% of IEC 60268-5 describes a speaker's label. It never proves an amplifier. Loudness: `level_ok` low end reaches the target, `level_edge` target inside the range, `level_top` only the top reaches it. Unknown minimum with an 8 ohm rating = `load_min_unk`.
  - `epdr` (ohm) and `phase` (degrees) are read when a source gives them. No record has them yet; never estimate them.
  - A receiver: every group of speakers alone (a centre counts as one speaker), then all together (`multi`). Two-channel watts are never multiplied; without an all-channel figure we test half the power and say so. Pre-outs decide between "add a power amplifier" and "replace the receiver".
  - Score and confidence are apart: `fit.why` / `sure()` never change the score, and a missing figure never raises it. Within 3 points (10 when the leader has low confidence) the better documented model comes first.
  - `matchBox()` weights `FW`: technical match 55, sources and wishes 20, room 15, price 10. It returns only the box, never extra gear, and counts why others were left out.
  - `advise()` answers a mismatch first for first / worth / limit / power / stereo, also when the owner is happy; for other questions it adds `aw_fix_first` and never says a plain yes.
  - `compare()` has no "gap not justified": `gap_open` = our facts neither explain nor refute it.
  - Facts: `minload` needs the maker's manual or specification; write "with the impedance setting" when the unit has to be switched. `ampw` must be the range into the speaker's nominal load. `python -m gear.validate audit` lists what deserves a second look.
- **Outside review, 29.12.2026.** An answer that recommends always names the part and a cost (exact models, or the lowest dated price of its kind plus the one fact still missing); "no" never carries a purchase. `answered()` = the 3.1 and 5.1 cards are the systems the next screen shows. `asm` (flag d) = 2.0 is our starting point, not a fact; `rel` (flags s, v, k) = two subs alike, different, not sure; without it they are never called identical. A high overall score only stops us from looking for something; a named question or area is always answered. `th_sides_*`, `th_ceil_*` = places nobody confirmed are conditions.
- **Room.** open side, furnishing, size and distance only widen or move an estimate. No text may say the room was measured.
- **Confidence** = how many of the facts the rules want are on file and from where. It is not a promise about the sound.
- **Reviews.** Link only: Spinorama, Audio Science Review and Erin's data are CC BY-NC-SA (no commercial use), magazines reserve their rights. No score, number or sentence is copied; the engine never reads the links.
- **Prices.** `price` USD, `price_eu` EUR, `price_uk` GBP; each has unit (pair/each), market, source and date. The engine takes the visitor's own currency first; another country's price is converted (`data/fx.json`), marked "estimate" and ranks lower. A price typed by the visitor belongs to that currency and stays on the device. No price: no package, a box to type one, and the compatibility check works as usual.
- **Kinds.** `kind` on a record: `power` (power amplifier), `pre` (preamplifier), `proc` (processor, `amps` 0). They are never put into a package and always get the "needs one more unit" answer. `one: true` = a single box, never doubled.
- **Not seen is not missing (29.12.2026).** `inputs`/`outputs` hold what the source showed. Only `full` (in a facts line `full=i`, `o` or `io`) says that the source counts that side; the rules may then say "it has none". Without it the text is "our source may not be complete, look at the back" and the verdict is unk or cond. An empty list is not allowed: leave the field out.
- **Unknown answers in a link** (`rk=avr`, typos) are dropped or read as the nearest kind by `sane()` in app.js, never drawn.
- **Waiting:** calculations run through `busy()` in app.js: the tap is painted first, the old answer stays faded, `#ga[aria-busy]` marks it. A test must wait for its end. Heights held while loading: `HOLD` in webgen/gear_pages.py.
- **Identified, ready, recommended** are three things: a record alone = identified; `validate.ready()` = enough facts for the rules; a package also needs a dated price for every part.
- **Coverage** (full / partial / missing) is computed by `validate.brands()` on every build and shown on the catalogue page. `coverage.json` holds only the wanted brands, the reason for a gap and the brands we count requests for. No target in models; about 110 brands is the working target.
- Owner reviews: no source allows a summary, so the pages say there is not enough information.
- Two-monthly round: the cloud run only reports (`update_report.json`: gone, changed, contradictions, old prices, dead review links). It cannot read meaning or find new models; that is the AI review in Ash's existing plan (TASKS.md, audio-advisor). No paid API.
- Counting, build route also: `rec` (a system was shown), `tweak` and `tw-<action>`, `lock`, `save`, `cmp`; `/ev/want-<id>` = someone picked a model we know but cannot match yet. Our own devices: open any advisor page once with `?me=1` and nothing is counted there (`?me=0` undoes it); automated browsers are never counted.
- Steps by channel (29.12.2026, approved by Ash): `/ev/src/<lang>-<route|hub>-<channel>-<visit|start|done>`, `track()` in app.js. Closed list `CHANNELS` (the build makes the empty pages from it), each step once per browser session, `done` only after an answer by the visitor, `ref=gx_test` = our own controlled test. The Admitad source (`src2`, REF_JS) is read, never written. Test: `PYTHONPATH=. python -m gear.tests.measure` after a build.
- Counting: `/ev/<lang>-<route>-<start|done|better|share|shared>` `/ev/miss-<brand>` (no record of that brand) and `/ev/gap-<brand>` (brand known, model not) are empty pages; one view = one event in Cloudflare Web Analytics. No cookie, no id, no typed text: only a brand from our own list, or `miss-other`.

## Restore
- Catalogue: `python -m gear.update restore 2026-12-28` = the 350 models before the big import (names in `gear/versions/`), then commit.
- Whole tool: `git revert <commit>`; the old cable finder is untouched in `webgen/audio_setup.py`.
- Take the advisor off the site and keep the finder: in `webgen/build.py` set `adv = False`.
- Stop one channel: `"on": false` in `gear/targets.json`.

## Connect a target (one time)
Put the names listed under `env` in GitHub > Settings > Secrets, set `"on": true`, `"status": "active"`, start the workflow with task `publish`, read `gear/report.json`.

## Check
`node gear/tests/engine.test.js`, `node gear/tests/acceptance.js`, `PYTHONPATH=. python -m gear.tests.ui` (real browser, after a build), `python -m gear.validate`, `python -m gear.publish drill`, `python -m gear.update test`, `python -m tools.user_check` (step `advisor`).

## Look of the section (Dealim Audio, 29.12.2026)
- Frame (header, footer, hero, trust lines) in `webgen/audio_shell.py`; styles in `webgen/audio_ui/` (`shell.css` = frame, `tool.css` = tool, articles, calculators and embeds). Only en/es audio pages use them; every other page keeps `page()` in build.py. Deals search, coupons and Telegram live in the footer; nothing floats over the tool.
- `gear/icons.js`: line icons shown in place of the emoji in the texts (`icons()` in app.js). A new emoji in i18n.js needs a line there, or it shows as it is.
- `stage()`, `options()`, `duel()` in app.js only draw what the engine returned. After a change of form height: measure again and update `HOLD` in gear_pages.py.
- Font: Hanken Grotesk, own file (OFL, licence next to it). Icons: Lucide (ISC).
