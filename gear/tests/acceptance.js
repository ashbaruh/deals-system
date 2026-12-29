/* Acceptance scenarios (29.12.2026): one mixed stereo + cinema system in an open room, and 36 visitors from different countries and budgets.
   Each scenario states what a careful adviser must and must not say. `node gear/tests/acceptance.js [table]` */
const E = require("../engine.js"), T = require("../i18n.js"), C = require("../catalog.json"), fs = require("fs"), path = require("path");
const fx = { ...JSON.parse(fs.readFileSync(path.join(__dirname, "../../data/fx.json"))) }; const FX = { EUR: fx.EUR || .937, GBP: fx.GBP || .7824 };
const g = i => { const x = C.items.find(p => p.id === i); if (!x) throw Error("no record " + i); return x; }, rows = []; let bad = 0;
const codes = r => (r.steps || []).flatMap(s => s.r.findings.map(f => f.code));
function t(name, fn) { let out, ok = true; try { out = fn(); } catch (e) { ok = false; out = e.message; } if (!ok) bad++; rows.push([ok ? "ok" : "FAIL", name, out]); }
const must = (c, m) => { if (!c) throw Error(m); };
const nm = p => p.brand + " " + p.model;
function build(q, rule) {
  const r = E.build(C, { dist: 3, fx: FX, ...q });
  r.picks.forEach(x => {
    must(x.total <= q.budget, "over budget"); must(x.parts.every(p => E.plugOk(p, q.country)), "wrong mains: " + x.parts.map(nm));
    must(x.parts.every(p => E.price(p, q.cur, {}, FX, q.country).v > 0), "a part without a price"); must(x.next && x.conf && T.en.kindCon[x.kind], "missing next step, confidence or drawback");
    must(x.est === x.parts.some(p => E.price(p, q.cur, {}, FX, q.country).kind === "est"), "a converted price is not marked");
    if (q.nb === "yes") must(!x.parts.some(p => p.type === "sub"), "a sub although neighbours are close");
    if (x.parts.some(p => (E.mains(p, q.country) || {}).level === "unk")) throw Error("unknown mains offered");
  });
  must(r.picks.length <= 3 && new Set(r.picks.map(x => x.pick)).size === r.picks.length, "roles"); rule && rule(r);
  return r.picks.map(x => `${x.pick}: ${x.parts.map(nm).join(" + ")} = ${Math.round(x.total)}${x.est ? "~" : ""} ${q.cur}, ${x.conf.level}`).join(" | ") || "nothing fits, free steps shown";
}
const some = r => must(r.picks.length, "no answer"), kind = (r, k) => must(r.picks.some(x => x.kind === k), "expected " + k);

// the mixed system: receiver + stereo amplifier + 2 subs, 4 x 4 m, right side open to a kitchen, sofa on the wall, 3 m
const room = { dist: 3, open: "yes", size: "m", sofa: "wall", country: "IL" }, own = ["denon-avr-x4700h", "vincent-sv-237mk", "neat-acoustics-momentum-sx3i", "svs-pb-2000", "goldenear-forcefield-5", "bluesound-node-icon", "dune-hd-homatics-box-r-4k-plus", "minidsp-umik-1"].filter(i => C.items.some(p => p.id === i));
t("mixed system: the exact generations are on file", () => { must(!E.val(g("svs-pb-2000"), "x") && g("svs-pb-2000").not.includes("svs-pb-2000-pro") && g("vincent-sv-237mk").not.includes("vincent-sv-237mkii"), "generations mixed"); return own.map(i => nm(g(i))).join(", "); });
t("mixed system: chain TV → X4700H → SV-237MK → SX3i + PB-2000", () => { const r = E.check({ source: "tv", box: g("denon-avr-x4700h"), amp2: g("vincent-sv-237mk"), spk: g("neat-acoustics-momentum-sx3i"), sub: g("svs-pb-2000"), ...room }), c = codes(r); must(r.verdict !== "ok" && r.verdict !== "no", "verdict " + r.verdict); must(c.includes("hy_preout_trap"), "pre-out trap"); must(c.includes("sens_conflict"), "86.5 / 87 dB conflict"); must(!c.includes("mains_no"), "mains"); return r.verdict + ": " + [...new Set(c)].join(", "); });
t("mixed system: second sub ForceField 5", () => { const r = E.check({ source: "tv", box: g("denon-avr-x4700h"), spk: g("neat-acoustics-momentum-sx3i"), sub: g("goldenear-forcefield-5"), ...room }), c = codes(r); must(c.includes("sub_lfe"), "sub output"); return [...new Set(c)].join(", "); });
t("mixed system: streamer into the Vincent", () => { const r = E.check({ source: "line", src: g("bluesound-node-icon"), box: g("vincent-sv-237mk"), spk: g("neat-acoustics-momentum-sx3i"), ...room }); must(r.verdict !== "no", r.verdict); return r.verdict + ": " + [...new Set(codes(r))].join(", "); });
for (const goal of ["movies", "music", "bass", "speech"]) t("mixed system: upgrade advice, goal " + goal, () => { const r = E.upgrade({ goal, items: own.map(g), ...room, sides: "one" }); must(r.free.length, "no free step"); must(!/sub/.test(r.next) || goal === "bass", "a third sub: " + r.next); must(r.keep.length, "keeps nothing"); return `next ${r.next}; free ${r.free.join(", ")}`; });
t("mixed system: layouts with a sofa on the wall and one open side", () => { const p = E.place({ sofa: "wall", sides: "one", open: "yes" }); must(p.find(x => x.id === "7.1").level !== "ok", "7.1 recommended"); return p.map(x => x.id + " " + x.level).join(", "); });

// beginners
t("ES 1000 films (the fault of 29.12)", () => build({ country: "ES", cur: "EUR", budget: 1000, goal: "movies", open: "yes" }, r => { some(r); must(!r.picks.some(x => x.parts.some(p => p.id === "denon-avr-s570bt")), "S570BT in Spain"); }));
t("US 1000 films", () => build({ country: "US", cur: "USD", budget: 1000, goal: "movies" }, some));
t("ES 500 one simple box", () => build({ country: "ES", cur: "EUR", budget: 500, goal: "simple" }, some));
t("GB 300 clear speech", () => build({ country: "GB", cur: "GBP", budget: 300, goal: "speech" }, r => { some(r); kind(r, "bar"); }));
t("US 250 music", () => build({ country: "US", cur: "USD", budget: 250, goal: "music" }));
t("DE 600 music, neighbours below", () => build({ country: "DE", cur: "EUR", budget: 600, goal: "music", nb: "yes" }, some));
t("FR 800 films and music, small flat, no side space", () => build({ country: "FR", cur: "EUR", budget: 800, goal: "both", sides: "none", size: "s", nb: "yes" }, some));
t("MX 700 films", () => build({ country: "MX", cur: "USD", budget: 700, goal: "movies" }));
t("ES 60: too little for anything", () => build({ country: "ES", cur: "EUR", budget: 60, goal: "movies" }, r => must(!r.picks.length, "something for 60 €")));
t("no country chosen: a 120 V unit is never offered", () => build({ country: "", cur: "USD", budget: 1000, goal: "movies" }, r => must(!r.picks.some(x => x.parts.some(p => p.id === "denon-avr-s570bt")), "S570BT without a country")));
t("Spanish reader living in the US, dollars", () => build({ country: "US", cur: "USD", budget: 900, goal: "both" }, some));
// bigger budgets
t("IT 2500 films, room for side speakers", () => build({ country: "IT", cur: "EUR", budget: 2500, goal: "movies", sides: "both" }, r => { some(r); kind(r, "th"); }));
t("DE 2000 both, open room", () => build({ country: "DE", cur: "EUR", budget: 2000, goal: "both", open: "yes" }, some));
t("IL 2000 both", () => build({ country: "IL", cur: "USD", budget: 2000, goal: "both", open: "yes" }, some));
t("US 3000 music", () => build({ country: "US", cur: "USD", budget: 3000, goal: "music" }, r => { kind(r, "st"); must(E.price(r.picks[0].parts[0], "USD", {}, FX, "US").v <= 2 * E.price(r.picks[0].parts[1], "USD", {}, FX, "US").v, "most of the money on the amplifier"); }));
t("GB 5000 films, loud, large", () => build({ country: "GB", cur: "GBP", budget: 5000, goal: "movies", loud: "high", size: "l", sides: "both" }, r => kind(r, "th")));
t("AU 4000 both", () => build({ country: "AU", cur: "USD", budget: 4000, goal: "both" }, some));
t("JP 1500 both (100 V)", () => build({ country: "JP", cur: "USD", budget: 1500, goal: "both" }, r => must(r.picks.every(x => x.mains.every(m => m.code !== "mains_near" && m.code !== "mains_same")), "120 V gear in Japan")));
t("BR 1200 films (127 and 220 V)", () => build({ country: "BR", cur: "USD", budget: 1200, goal: "movies" }, r => must(r.picks.every(x => x.parts.every(p => !E.mains(p, "BR") || ["uni", "sel", "reg"].includes(E.val(p, "mains")))), "a single-voltage unit in Brazil")));
t("KR 1500 music (220 V, 60 Hz)", () => build({ country: "KR", cur: "USD", budget: 1500, goal: "music" }));
t("CA 1500 speech", () => build({ country: "CA", cur: "USD", budget: 1500, goal: "speech" }, some));
// checks that must fail or stay open
const chk = (q, rule) => { const r = E.check({ dist: 3, ...q }); rule(r, codes(r)); return r.verdict + ": " + [...new Set(codes(r))].join(", "); };
t("120 V receiver in Spain", () => chk({ source: "tv", box: g("denon-avr-s570bt"), spk: g("mission-lx-4-mkii"), country: "ES" }, (r, c) => must(r.verdict === "no" && c.includes("mains_no"), r.verdict)));
t("230 V receiver version in the US", () => chk({ source: "tv", box: g("denon-avc-s670h"), spk: g("polk-audio-t15"), country: "US" }, (r, c) => must(r.verdict !== "ok" && c.some(x => /^mains_/.test(x) && x !== "mains_ok"), c.join())));
t("power amplifier without a preamplifier", () => chk({ source: "tv", box: g("emotiva-basx-a2"), spk: g("dynaudio-emit-20"), country: "US" }, (r, c) => must(c.includes("need_preamp") && r.verdict !== "ok", r.verdict)));
t("processor without power amplifiers", () => chk({ source: "tv", box: g("emotiva-xmc-2"), spk: g("dynaudio-emit-20"), country: "US" }, (r, c) => must(c.includes("needs_power_amp"), c.join())));
t("MC cartridge into an MM input", () => chk({ source: "tt", cart: g("ortofon-quintet-red"), box: g("denon-pma-600ne"), country: "DE" }, (r, c) => must(c.includes("cart_mc"), c.join())));
t("digital-only streamer into an analogue amplifier", () => chk({ source: "line", src: g("lumin-u2"), box: g("rega-brio-mk7"), country: "GB" }, (r, c) => must(c.includes("dig_need_dac"), c.join())));
t("typed-in amplifier, nothing known", () => chk({ source: "line", box: E.custom("amp", { name: "x", inputs: ["line"] }), spk: g("dynaudio-emit-20"), country: "ES" }, r => must(r.verdict === "unk" || r.verdict === "cond", r.verdict)));
t("wireless Sonos sub with another maker's receiver", () => chk({ source: "tv", box: g("denon-avr-x3800h"), spk: g("polk-audio-t15"), sub: g("sonos-sub-4"), country: "US" }, (r, c) => must(r.verdict === "no" && c.includes("sub_eco_no"), r.verdict + c)));
t("good match: PMA-600NE + easy speakers in Germany", () => chk({ source: "line", box: g("denon-pma-600ne"), spk: g("polk-audio-t15"), country: "DE" }, r => must(r.verdict !== "no", r.verdict)));
// upgraders
const up = (goal, ids, rule, q) => { const r = E.upgrade({ goal, items: ids.map(g), dist: 3, ...q }); rule(r); return `next ${r.next}; free ${r.free.join(", ")}`; };
t("complete system: advice is not to buy", () => up("speech", ["denon-avr-x3800h", "monitor-audio-silver-300-8g", "monitor-audio-silver-centre-8g", "monitor-audio-anthra-w10"], r => must(/none/.test(r.next), r.next)));
t("weak bass, two speakers, no sub", () => up("bass", ["denon-pma-600ne", "polk-audio-t15"], r => must(r.free.length >= 2, "no free steps")));
t("speech with a soundbar", () => up("speech", ["sonos-beam-gen-2"], r => must(r.free.length, "no free steps")));
t("owner of a measuring microphone", () => up("bass", ["denon-avr-x3800h", "dynaudio-emit-20", "rel-t-5x", "minidsp-umik-1"], r => must(r.free.includes("fr_rew"), "microphone not used")));
// comparing
t("price without a currency rate is never guessed", () => { must(E.price(g("klipsch-rp-600m-ii"), "USD", {}, {}).v == null, "guess"); return "no price shown"; });
t("different bass measurements are flagged", () => { const x = E.compare([g("q-acoustics-3040c"), g("polk-audio-t15")], { cur: "USD", own: {}, fx: FX }); must(x.rows.length, "no rows"); return x.notes.map(n => n.code || n).join(", "); });

if (process.argv[2]) rows.forEach(r => console.log(r.join(" | "))); else rows.filter(r => r[0] !== "ok").forEach(r => console.log(r.join(" | ")));
console.log(bad ? `${bad} of ${rows.length} scenarios failed` : `OK: ${rows.length} acceptance scenarios`); process.exit(bad ? 1 : 0);
