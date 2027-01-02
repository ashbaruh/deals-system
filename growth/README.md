# Audio growth pages (29.12.2026)

Question pages, scenario library, small calculators to embed, audio sitemap. English and Spanish. All figures come from the engine and the catalogue on every build.

| File | Holds |
|---|---|
| `growth/topics.py` | All texts EN/ES: 6 question pages, library, embed page, table heads |
| `growth/scenarios.js` | 39 cases as answers. `node growth/scenarios.js table` shows them. Results are never typed |
| `growth/data.js` | Tables, counts and the slim model list for the calculators |
| `growth/calc.js` | Five calculators (amp, spl, layout, sub, compare). No rule of its own: calls `GearEngine` |
| `growth/pages.py` | Builds everything. Called once at the end of `webgen/build.py`, the only line outside this folder |
| `growth/test.js` | `node growth/test.js`, after a build, together with the gear tests |
| `growth/ui.py` | `PYTHONPATH=. python3 -m growth.ui`, after a build: every page and calculator in a real browser, EN+ES, phone and desktop |
| `data/audio_lastmod.json` | True last-change dates for `sitemap-audio.xml`, written by the build |

- If the engine or catalogue breaks something here, the build prints it and puts the last published version of these pages back from git (`keep_last`). `growth` in tools/user_check.py makes the gate keep the previous site when a page or calculator is missing.
- Addresses that are in both sitemaps get the same true date (`sitemap()` corrects sitemap.xml).
- A letter changed in `KEYS` of `gear/app.js`: change it in `KEYS` of `growth/scenarios.js` and in `toolLink` of `growth/calc.js`. The test compares them.
- A new text code in the engine is picked up by prefix (`CODES` in `data.js`).
- `HOLD` in `scenarios.js`: records with a known error, kept out of cases and calculators until the catalogue is corrected. A socket is "no" only where the catalogue says the source counts that side (`full`, see gear/README.md); otherwise "not verified". An empty output list without `full` counts as not verified.
- New page: a real question, own data, a source for each fact. No page per model, brand or number, except the GEO pilot of 31.12.2026: four speakers in `growth/models.py` (Ash). No fifth one before the pilot is measured.
- Tags: `ref=aud_embed_<calculator>` from other sites, `slot=scn_<case>`, `slot=art_<page>`, `slot=calc_<calculator>` inside ours. Count: `/ev/<lang>-calc-<calculator>`, once per page view and only after a change by the visitor. Nothing is counted inside a frame on another site (`no-transform` in `_headers`).
- Off switch: remove the two lines in `webgen/build.py`.
- `min8` (1.1.2027, Ash): published minimum impedance of the 8-ohm speakers, /en/audio/8-ohm-speakers-minimum-impedance and /es/audio/altavoces-8-ohmios-impedancia-minima. Counted from the catalogue on every build (`min8` in `data.js`). The LinkedIn and Medium articles quote the count of 1.1.2027: 71 of 77 below 6.4 ohm, 27 below 4. The page names both samples since 2.1.2027 (77, then 95), what was added, and the result for current models only.
