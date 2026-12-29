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
// 11 the wider catalogue of 28.12.2026: the scenarios Ash asked for
const FX = { EUR: 0.937, GBP: 0.7824 }, has = i => ok(g(i), "missing record " + i), code = (x, c) => x.steps.some(s => s.r.findings.some(f => f.code === c)), say = x => x.steps.forEach(s => texts(s.r.findings));
["sonos-arc", "sonos-arc-ultra", "sonos-beam-gen-2", "sonos-ray", "dynaudio-emit-20", "hegel-h190v", "monitor-audio-silver-centre-8g"].forEach(has);
r = E.check({ source: "tv", box: g("hegel-h190v"), spk: g("dynaudio-emit-20"), dist: 3 }); ok(code(r, "level_ok") || code(r, "level_edge"), "Dynaudio with an amplifier: loudness is calculated"); say(r);
r = E.check({ source: "line", box: E.custom("amp", { name: "x", inputs: ["line"] }), spk: g("dynaudio-emit-20"), dist: 3 }); ok(r.verdict === "unk", "no power on file stays unverified, never ok: " + r.verdict); say(r);
r = E.upgrade({ goal: "speech", items: [g("denon-avr-x3800h"), g("monitor-audio-silver-300-8g"), g("monitor-audio-silver-centre-8g"), g("monitor-audio-anthra-w10")], dist: 3 }); ok(r.keep.length === 4 && r.next === "nx_none_calibrate", "Monitor Audio system with centre and sub: " + r.next);
r = E.check({ source: "tv", box: g("denon-avr-x3800h"), spk: g("monitor-audio-silver-300-8g"), sub: g("monitor-audio-anthra-w10"), dist: 3 }); ok(code(r, "sub_lfe") && r.cross, "Monitor Audio + sub"); say(r);
ok(E.line(g("monitor-audio-silver-300-8g")) === E.line(g("monitor-audio-silver-centre-8g")) && E.line(g("dynaudio-emit-10")) === E.line(g("dynaudio-emit-25c")) && E.line(g("dynaudio-emit-10")) !== E.line(g("dynaudio-evoke-25c")) && E.line(g("bowers-wilkins-706-s3")) === E.line(g("bowers-wilkins-htm71-s3")), "series");
// a missing price: no package, a clear request, and compatibility still works; with a typed price the system is built inside the budget
r = E.build(C, { goal: "music", budget: 5000, cur: "USD", dist: 3, fx: FX, must: g("dynaudio-emit-20") }); ok(!r.picks.length && r.needPrice === g("dynaudio-emit-20"), "no price, no package");
r = E.build(C, { goal: "music", budget: 5000, cur: "USD", dist: 3, fx: FX, must: g("dynaudio-emit-20"), own: { "dynaudio-emit-20": 1100 } }); ok(r.picks.length && r.picks.every(p => p.parts.includes(g("dynaudio-emit-20")) && p.total <= 5000), "typed price builds around the model"); r.picks.forEach(p => texts(p.notes.filter(x => x.code)));
for (const m of ["klipsch-rp-600m-ii", "sonos-arc-ultra", "rel-t-5x", "hegel-h190v", "bowers-wilkins-htm71-s3"]) { r = E.build(C, { goal: "both", budget: 9000, cur: "GBP", dist: 3, fx: FX, must: g(m) }); ok(r.needPrice || r.picks.every(p => p.parts.includes(g(m))), "must " + m); }
// 12 mains and country of use (29.12.2026: a 120 V receiver was recommended in Spain)
const US = g("denon-avr-s570bt"), M = (p, c) => (E.mains(p, c) || {}).code;
ok(M(US, "ES") === "mains_no" && M(US, "IL") === "mains_no" && M(US, "US") === "mains_ok" && M(US, "") === "mains_ask" && !E.plugOk(US, "ES") && !E.plugOk(US, "") && E.plugOk(US, "US"), "S570BT " + M(US, "ES") + M(US, "US"));
r = E.check({ source: "tv", box: US, spk: g("mission-lx-4-mkii"), country: "ES", dist: 3 }); ok(r.verdict === "no" && code(r, "mains_no"), "check in Spain: " + r.verdict); say(r);
ok(M(g("denon-avr-x3800h"), "ES") === "mains_reg" && M(g("epson-eh-ls12000b"), "JP") === "mains_uni" && !E.mains(g("dynaudio-emit-20"), "ES") && M(E.custom("amp", { name: "x" }), "ES") === undefined, "versions, universal and passive");
for (const c of Object.keys(E.GRID)) C.items.forEach(x => { const m = E.mains(x, c); if (m) texts([m]); });
for (const c of ["ES", "US", "GB", "DE", "IL", "MX", "BR", "JP", "KR", "AU", "CA", ""]) for (const [cur, b] of [["EUR", 1000], ["USD", 700], ["GBP", 3000], ["USD", 8000]]) for (const goal of ["movies", "music", "simple", "both"]) E.build(C, { goal, budget: b, cur, dist: 3, sides: "both", open: "yes", soft: "no", size: "l", nb: "yes", sofa: "wall", fx: FX, country: c }).picks.forEach(p => {
  ok(p.total <= b && p.parts.every(x => E.plugOk(x, c)), `voltage ${c} ${names(p)}`); ok(["high", "mid", "low"].includes(p.conf.level) && p.conf.why.every(k => T.en.cfw[k] && T.es.cfw[k]) && p.tips.every(k => T.en.tips[k] && T.es.tips[k]) && T.en.pick[p.pick] && T.es.pick[p.pick], "role, confidence, tips"); texts([p.next, ...p.mains, ...p.notes.filter(x => x.code)]); p.unknown.forEach(z => z.k.forEach(k => ok(T.en.f[k] && T.es.f[k], "unknown " + k)));
  if (p.parts.some(x => E.mains(x, c) && E.mains(x, c).level === "unk")) ok(p.conf.level !== "high" && p.conf.why.includes("cf_mains"), "unverified mains is not said"); ok(!p.parts.some(x => (E.mains(x, c) || {}).code === "mains_ver2"), "a version for another voltage"); });
{ const q = { goal: "both", budget: 2000, cur: "GBP", dist: 3, fx: FX, country: "GB" }, z = E.build(C, q).picks, roles = z.map(p => p.pick); ok(roles[0] === "balanced" && new Set(roles).size === roles.length, "roles " + roles); const v = z.find(p => p.pick === "value"); ok(!v || v.total <= z[0].total * .8, "value is clearly cheaper"); }
// price kinds: a shop in the country, a shop elsewhere, a conversion
ok(E.price(g("klipsch-rp-600m-ii"), "GBP", {}, FX, "GB").kind === "home" && E.price(g("klipsch-rp-600m-ii"), "GBP", {}, FX, "ES").kind === "shop" && E.price(g("klipsch-rp-600m-ii"), "EUR", {}, FX, "ES").kind === "est", "price kinds");
// the room changes the loudness estimate, and only that
{ const a = g("denon-pma-600ne"), s = g("mission-lx-4-mkii"), lo = o => E.drive(a, s, 4, "mid", o).findings.find(x => /^level/.test(x.code)).data; ok(lo({ open: "no", soft: "no" }).lo > lo({ open: "yes", soft: "yes" }).lo, "a bare closed room is louder"); }
{ const R = require(G + "/reviews.json"); Object.keys(R).forEach(k => { has(k); R[k].forEach(x => ok(x.n && /^https:/.test(x.u) && ["lab", "press", "maker"].includes(x.k) && Object.keys(x).sort().join() === "d,k,n,u", "review link holds nothing but a link: " + k)); }); }
ok(["w"].every(k => C.items.every(x => ["box", "port", "mains", "psu"].every(f => !x.f[f] || T.en[k][x.f[f].v] && T.es[k][x.f[f].v]))), "words of the table");
// money: own market first, another country converted and marked, one box is not doubled
ok(E.price(g("klipsch-rp-600m-ii"), "GBP", {}, FX).kind === "shop" && E.price(g("klipsch-rp-600m-ii"), "USD", {}, FX).kind === "est" && Math.abs(E.price(g("klipsch-rp-600m-ii"), "USD", {}, FX).v - 489.99 / .7824) < 1, "pound to dollar"); ok(E.price(g("klipsch-rp-600m-ii"), "USD", {}, .9).v == null, "no pound rate, no guess");
ok(E.price(g("bluesound-pulse-m"), "GBP", {}, FX).v === 429, "one box counted once"); for (const cur of ["USD", "EUR", "GBP"]) for (const goal of ["movies", "music", "simple"]) for (const budget of [400, 1500, 6000]) E.build(C, { goal, budget, cur, dist: 3, sides: "both", fx: FX }).picks.forEach(p => { ok(p.total <= budget && p.parts.every(x => !x.kind && E.price(x, cur, {}, FX).v > 0), "pick " + names(p)); });
// new kinds of gear
r = E.check({ source: "tv", box: g("emotiva-basx-a2"), spk: g("dynaudio-emit-20") }); ok(r.verdict === "need" && code(r, "need_preamp"), "a power amplifier needs a preamp"); say(r);
r = E.check({ source: "tv", box: g("emotiva-xmc-2"), spk: g("dynaudio-emit-20") }); ok(code(r, "needs_power_amp"), "a processor needs power"); say(r);
r = E.check({ source: "tt", cart: g("ortofon-quintet-red"), box: g("denon-pma-600ne") }); ok(code(r, "cart_mc"), "MC on an MM input"); say(r); r = E.check({ source: "tt", cart: g("ortofon-2m-red"), src: g("rega-planar-2"), box: g("denon-pma-600ne") }); ok(r.verdict === "ok", "MM on MM: " + r.verdict); say(r);
r = E.check({ source: "tv", src: g("nvidia-shield-tv-pro"), box: g("denon-avr-x3800h") }); ok(code(r, "pl_hdmi"), "player into a receiver"); say(r); r = E.check({ source: "tv", src: g("epson-eh-tw7000"), box: g("sonos-arc-ultra") }); ok(code(r, "pj_other"), "projector and bar"); say(r);
r = E.check({ source: "line", src: g("lumin-u2"), box: g("rega-brio-mk7") }); ok(code(r, "dig_need_dac"), "digital-only streamer into an analogue amplifier: " + JSON.stringify(r.steps[0].r.findings.map(x => x.code))); say(r); r = E.check({ source: "pc", box: g("fiio-k11"), spk: g("sennheiser-hd-600") }); ok(code(r, "hp_high") || code(r, "hp_ok"), "headphones"); say(r);
const srcs = C.items.filter(x => ["tv", "player", "projector"].includes(x.type)), lines = C.items.filter(x => ["streamer", "dac", "phono", "player"].includes(x.type)), heads = by("headphone"), boxes = C.items.filter(x => ["avr", "amp", "soundbar", "active", "streamer", "dac"].includes(x.type));
for (const b of boxes) { srcs.forEach(x => say(E.check({ source: "tv", src: x, box: b }))); lines.forEach(x => say(E.check({ source: "line", src: x, box: b }))); heads.slice(0, 12).forEach(x => say(E.check({ source: "pc", box: b, spk: x }))); by("cartridge").slice(0, 14).forEach(x => say(E.check({ source: "tt", cart: x, box: b }))); }
for (const t of ["headphone", "cartridge", "projector", "player", "calib", "dac", "streamer", "phono", "tv", "turntable", "active"]) { const v = by(t); for (let i = 0; i + 1 < v.length; i++) { const x = E.compare([v[i], v[i + 1]], { cur: "GBP", own: {}, fx: FX }); texts(x.notes); x.rows.forEach(z => ok(T.en.f[z.k] && T.es.f[z.k], "field " + z.k)); } }
r = E.upgrade({ goal: "bass", items: [g("denon-avr-x3800h"), g("dynaudio-emit-20"), g("rel-t-5x"), g("minidsp-umik-1"), g("minidsp-2x4-hd")], dist: 3 }); ok(r.free.includes("fr_rew") && r.free.includes("fr_dsp"), "owned measuring tools are used");
C.items.forEach(x => { if (x.f.use) ok(T.en.io[x.f.use.v] && T.es.io[x.f.use.v], "use"); });
const fields = new Set(C.items.flatMap(x => ["inputs", "outputs"].flatMap(k => x.f[k] ? x.f[k].v : []))); fields.forEach(x => ok(T.en.io[x] && T.es.io[x], "socket " + x));
const eq = new Set(C.items.flatMap(x => x.f.eq ? x.f.eq.v : [])); eq.forEach(x => ok(T.en.eq[x] && T.es.eq[x], "eq " + x));
const same = (a, b, p) => Object.keys(a).forEach(k => { ok(k in b, "es lacks " + p + k); if (typeof a[k] === "object") same(a[k], b[k], p + k + "."); }); same(T.en, T.es, ""); same(T.es, T.en, "");
console.log(bad ? `${bad} of ${n} checks failed` : `OK: ${n} checks`); process.exit(bad ? 1 : 0);
