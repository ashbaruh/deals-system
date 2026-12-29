# audio_shorts: vertical videos of the audio advisor

Each video opens the real tool from `public/` inside a drawn phone, presses it, and films the answer. English and Spanish, 1080x1920, 20 to 33 seconds.
Nothing in this folder publishes. It does not import or change the engine, the catalogue or the site.

| File | What it does |
|---|---|
| scripts.py | All scripts, EN and ES side by side. The only file to edit for a new topic |
| stage.html | The look: colours, headline, phone, camera, room drawing, loudness bars, cable chain, number cards, list, end card |
| sound.py | Kokoro voice, music and effects made by formula (no samples, no licence needed) |
| film.py | Renders. `python -m audio_shorts.film make watts en` |
| verify.py | Presses through every script and says which videos are no longer true. Run it before any upload |
| auto.py | Makes a new "two budgets" video from today's answers, with no writing |
| check.py | Size, length, loudness, black or frozen picture, captions |
| facts.js | Numbers said in a video and not visible on the phone, asked from the engine |
| export.py | Readable scripts and texts per channel |
| workflow.proposed.yml | A GitHub job, off. See the first lines of the file |

## New topic
1. Copy an entry in scripts.py. `q` holds the tool's answers, in the letters of its address. `do` holds the steps.
2. Every number spoken or drawn needs a `must` line (words on the tool's screen) or a `facts` line (asked from the engine).
3. `python -m audio_shorts.film still <topic> en 1.5 /tmp/x-sheet.jpg` gives a sheet of frames. Look at it in both languages.
4. `make`, then look at full-size frames. Nothing important below 1540 px: the apps put their own buttons there.

## Rules
- Before a product appears: read the maker's page. HOLD in scripts.py lists models whose data here is wrong; verify.py fails if one is shown.
- Say "in our catalogue", never "we tested" or "we listened". No "cheapest", no "live prices". Date the prices.
- Symbols: Noto Color Emoji (OFL). Font: Rubik (OFL). Voice: Kokoro (Apache 2.0). No manufacturer photos, logos or outside music.
- Links use `ref=gx_<channel>_<topic>`: tt, ys, tg, fb, ig, th.
