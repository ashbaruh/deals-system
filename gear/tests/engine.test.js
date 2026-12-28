/* node gear/tests/engine.test.js : acceptance scenarios of the 28.12.2026 brief + every text exists in both languages. */
const fs = require("fs"), path = require("path"), G = path.join(__dirname, ".."), E = require(G + "/engine.js"), T = require(G + "/i18n.js"), C = require(G + "/catalog.json");
let bad = 0, n = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log("FAIL", m); } }, g = i => C.items.find(x => x.id === i), fx = 0.9, names = x => x.parts.map(p => p.id).join("+");
const texts = l => l.forEach(x => ["en", "es"].forEach(L => { const t = T.fill(T[L].code[x.code] || "", x.data); ok(t && !/\{|undefined|NaN/.test(t), `${L} text ${x.code}`); }));
// 1 beginner without models, both currencies, every goal
for (const cur of ["USD", "EUR"]) for (const goal of ["speech", "movies", "music", "both", "simple"]) for (const budget of [300, 600, 1200, 2500]) for (const sides of [undefined, "both", "one", "none"]) {
  const r = E.build(C, { goal, budget, cur, dist: 3, sides, sofa: "wall", fx });
  ok(r.picks.length <= 3, "more than three"); if (budget >= 600) ok(r.picks.length >= 1, `nothing for ${goal} ${budget} ${cur}`);
  r.picks.forEach(p => { ok(p.total <= budget, `over budget ${names(p)}`); ok(p.parts.every(x => E.price(x, cur, {}, fx).v > 0), "missing price"); ok(!p.notes.some(x => x.level === "no"), "mismatch in a pick"); if (sides === "none" || sides === "one") ok(!/^[5-9]/.test(p.layout || "") || p.kind === "bar", "surrounds without a place"); texts(p.notes.filter(x => x.code)); });
}
// 2 budget too low: an honest empty answer
let r = E.build(C, { goal: "movies", budget: 60, cur: "USD", dist: 3 }); ok(!r.picks.length && r.cheapest && r.cheapest.v > 60, "low budget");
// 3 commission or a missing link cannot change the ranking
const D = JSON.parse(JSON.stringify(C)); D.items.forEach((x, i) => { x.commission = i % 9; x.affiliate = i % 2 ? "https://x" : null; });
for (const b of [500, 1500, 3000]) ok(JSON.stringify(E.build(C, { goal: "both", budget: b, cur: "USD", dist: 3 }).picks.map(names)) === JSON.stringify(E.build(D, { goal: "both", budget: b, cur: "USD", dist: 3 }).picks.map(names)), "commission changed the order");
ok(!/commission\s*[*+><=]|affiliate\s*[.?[]/.test(fs.readFileSync(G + "/engine.js", "utf8")), "engine reads commission"); ok(!C.items.some(x => "commission" in x || x.f.commission), "commission stored in the catalogue");
// 4 upgrade with old gear
for (const goal of ["speech", "bass", "loud", "surround", "clear"]) { r = E.upgrade({ goal, items: [g("denon-avr-x4700h"), g("neat-acoustics-momentum-sx3i"), g("svs-pb-2000")], dist: 3, sides: "one", sofa: "wall" }); ok(r.free.length && T.en.next[r.next] && T.es.next[r.next], "upgrade " + goal + " " + r.next); r.free.forEach(k => ok(T.en.free[k] && T.es.free[k], "free " + k)); r.keep.forEach(k => ok(T.en.keep[k.code] && T.es.keep[k.code], k.code)); texts(r.limits); }
// advice must fit what the person owns (28.12.2026: subwoofer tips were given to people without one)
for (const b of ["denon-pma-600ne", "fosi-audio-v3", "jbl-bar-1000mk2"]) for (const nb of ["yes", "no"]) for (const goal of ["speech", "bass", "loud", "surround", "clear"]) { const bar = /bar/.test(b); r = E.upgrade({ goal, nb, items: bar ? [g(b)] : [g(b), g("kef-q1-meta")], dist: 3 }); ok(!r.free.some(k => /fr_(sub_pos|phase|two_subs|calib|upmix|center_level)/.test(k)), b + " " + goal + " " + r.free); ok(r.next !== "nx_none_nb" && T.en.next[r.next] && T.es.next[r.next], r.next); r.free.forEach(k => ok(T.en.free[k] && T.es.free[k], k)); }
// 5 an incompatible pair, 6 a missing model
const act = C.items.find(x => x.type === "active"), amp = g("denon-pma-600ne"); r = E.check({ source: "tv", box: amp, spk: act }); ok(r.verdict === "no", "active speakers on an amplifier must be refused: " + r.verdict); r.steps.forEach(s => texts(s.r.findings));
r = E.check({ source: "tt", box: E.custom("amp", { name: "x", inputs: ["line"], w: 50 }), spk: E.custom("speaker", { name: "y" }), dist: 3 }); ok(["need", "unk"].includes(r.verdict), "missing model: " + r.verdict); r.steps.forEach(s => texts(s.r.findings));
// 7 the internal room case: conditional, never "ok", and Pre Out is not taken for a bypass input
r = E.check({ source: "tv", box: g("denon-avr-x4700h"), amp2: g("vincent-sv-237mk"), spk: g("neat-acoustics-momentum-sx3i"), sub: g("svs-pb-2000"), dist: 3 }); const codes = r.steps.flatMap(s => s.r.findings.map(x => x.code));
ok(r.verdict !== "ok" && codes.includes("hy_preout_trap") && codes.includes("sens_conflict"), "room case " + codes); r.steps.forEach(s => texts(s.r.findings));
// 8 generations stay apart, conflicts are kept
for (const [a, b] of [["svs-pb-2000", "svs-pb-2000-pro"], ["vincent-sv-237mk", "vincent-sv-237mkii"]]) ok(g(a) && g(b) && g(a).not.includes(b), a + " / " + b);
const s = g("neat-acoustics-momentum-sx3i").f.sens; ok([s.v, ...s.alt.map(x => x.v)].sort().join().includes("86.5,87"), "86.5 and 87 both kept");
// 9 every amplifier with every speaker, sub and TV gives a text
const by = t => C.items.filter(x => x.type === t);
for (const a of [...by("amp"), ...by("avr"), ...by("soundbar"), ...by("active")]) { for (const x of by("speaker")) texts(E.drive(a, x, 3, "mid").findings); for (const x of by("sub")) texts(E.subTo(a, x).findings); for (const x of by("tv")) texts(E.tvTo(x, a).findings); texts(E.ttTo(null, a).findings); }
// 10 layouts, fixes, comparison
for (const so of ["wall", "free", undefined]) for (const si of ["both", "one", "none", undefined]) for (const ce of ["yes", "no", undefined]) for (const nb of ["yes", "no"]) E.place({ sofa: so, sides: si, ceil: ce, nb }).forEach(x => x.why.forEach(w => ok(T.en.why[w] && T.es.why[w], "why " + w)));
ok(E.place({ sofa: "wall", sides: "both" }).find(x => x.id === "7.1").level !== "ok", "7.1 with the sofa on the wall");
for (const a of by("avr")) for (const l of Object.keys(T.en.lay)) texts(E.avrLayout(a, l).findings);
for (const k of ["speech", "bass", "place", "lr", "sync", "tired"]) { const h = {}; let x = E.fix(k, h), i = 0; while (x.step && i++ < 20) { ok(T.en.fix[x.step] && T.es.fix[x.step], "fix " + x.step); h[x.step] = "same"; x = E.fix(k, h); } ok(!x.step, "fix never ends " + k); x = E.fix(k, { [E.fix(k, {}).step]: "better" }); ok(x.solved, "solved " + k); }
for (const t of ["speaker", "amp", "avr", "sub", "soundbar"]) { const v = by(t); for (let i = 0; i + 1 < v.length; i++) { const x = E.compare([v[i], v[i + 1]], { cur: "USD", own: {}, fx }); texts(x.notes); if (x.gap) ok(T.en.gap[x.gap.code] && T.es.gap[x.gap.code], x.gap.code); x.rows.forEach(z => ok(T.en.f[z.k] && T.es.f[z.k], "field " + z.k)); } }
const fields = new Set(C.items.flatMap(x => ["inputs", "outputs"].flatMap(k => x.f[k] ? x.f[k].v : []))); fields.forEach(x => ok(T.en.io[x] && T.es.io[x], "socket " + x));
const eq = new Set(C.items.flatMap(x => x.f.eq ? x.f.eq.v : [])); eq.forEach(x => ok(T.en.eq[x] && T.es.eq[x], "eq " + x));
const same = (a, b, p) => Object.keys(a).forEach(k => { ok(k in b, "es lacks " + p + k); if (typeof a[k] === "object") same(a[k], b[k], p + k + "."); }); same(T.en, T.es, ""); same(T.es, T.en, "");
console.log(bad ? `${bad} of ${n} checks failed` : `OK: ${n} checks`); process.exit(bad ? 1 : 0);
