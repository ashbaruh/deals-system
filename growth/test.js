/* Audio growth pages: node growth/test.js  (after a build it also checks the files in public/)
   1 letters equal gear/app.js  2 every scenario runs in both languages  3 calculators with the slim list = engine with the full catalogue
   4 every sentence exists EN+ES  5 pages: canonical, hreflang pair, JSON-LD, one h1, no unfilled {…}, no buy links, internal links exist, sitemap */
"use strict";
const fs = require("fs"), path = require("path"), assert = require("assert"), R = path.join(__dirname, ".."), read = p => fs.readFileSync(path.join(R, p), "utf8");
const E = require("../gear/engine.js"), K = require("./calc.js"), S = require("./scenarios.js"), G = require("./data.js"), C = require("../gear/catalog.json"), T = require("../gear/i18n.js");
let n = 0; const ok = (c, m) => { n++; assert(c, m); };

const app = read("gear/app.js"), m = app.match(/KEYS = (\{[^}]*\})/); ok(m, "KEYS not found in app.js");
const keys = Function("return " + m[1])(); Object.keys(S.KEYS).forEach(k => ok(keys[k] === S.KEYS[k], `key ${k}: app.js has ${keys[k]}, scenarios.js ${S.KEYS[k]}`));
const letters = Object.values(keys); K.KINDS.forEach(k => ["en", "es"].forEach(L => { const u = K.toolLink(k, L, { a: "A", sp: "B", sb: "C", d: 3, v: "mid", sofa: "wall", sides: "one", ceil: "no", nb: "yes", x: "X", y: "Y" }); new URLSearchParams(u.split("?")[1]).forEach((v, q) => ok(letters.includes(q), `calc ${k}: unknown letter ${q}`)); }));

const all = S.all(); ok(all.length >= 30, "30 scenarios"); ok(new Set(all.map(x => x.id)).size === all.length, "ids");
all.forEach(x => ["en", "es"].forEach(L => { const o = x.out[L]; ok(o.title && o.head && o.tip && o.parts.length, x.id + " " + L); ok(!/undefined|NaN|\{\w+\}/.test(JSON.stringify(o)), x.id + " " + L + " has a hole"); }));
all.forEach(x => ok(!S.HOLD.some(h => JSON.stringify([x.ids, x.link]).includes(h)), x.id + " uses a record on hold")); S.HOLD.forEach(h => ok(!G.items.some(p => p.id === h), "on hold: " + h));
all.filter(x => x.r === "build").forEach(x => ok(x.total <= x.q.budget * 1.151, x.id + " over budget"));

const full = {}; C.items.forEach(p => full[p.id] = G.clean(p)); const of = t => G.items.filter(p => t.test(p.type)), amps = of(/^(amp|avr)$/), spk = of(/^speaker$/), subs = of(/^sub$/), strip = r => JSON.stringify(r.map(x => [x.code, x.level, x.data]));
for (let i = 0; i < 6000; i++) {
  const a = amps[i * 37 % amps.length], s = spk[i * 101 % spk.length], b = subs[i * 13 % subs.length], y = spk[(i * 53 + 7) % spk.length], v = ["low", "mid", "high"][i % 3], d = 2 + i % 4, r = K.amp({ a, sp: s, d, v });
  ok(strip(r.findings) === strip(E.drive(full[a.id], full[s.id], d, v, {}).findings), a.id + " + " + s.id); ok(strip(K.sub({ sp: s, box: a, sb: b }).findings.filter(x => x.code !== "sub_small")) === strip(E.subTo(full[a.id], full[b.id]).findings), a.id + " + " + b.id);
  ok(JSON.stringify(E.crossover(s)) === JSON.stringify(E.crossover(full[s.id])), "crossover " + s.id);
  const q = { cur: "USD", fx: { EUR: .9, GBP: .8 }, own: {} }; if (s !== y) ok(strip(K.compare(Object.assign({ x: s, y }, q)).notes) === strip(E.compare([full[s.id], full[y.id]], q).notes), "compare " + s.id);
  ["en", "es"].forEach(L => r.findings.concat(E.subTo(a, b).findings, s !== y ? K.compare(Object.assign({ x: s, y }, q)).notes : []).forEach(x => { const t = K.say(x, G.text[L], L, ["A", "B"]); ok(t && !/\{|undefined|NaN/.test(t), x.code + " " + L); }));
}
/* 30.12.2026: figures typed into the small tables */
{ const E1 = require("../gear/engine.js"), t = read("gear/topics.py"), L = (id, sides) => E1.place({ sofa: "wall", sides, ceil: "yes" }).find(x => x.id === id).level;
  ok(["2.0", "2.1", "3.1"].every(i => L(i, "both") === "ok" && L(i, "one") === "ok") && ["5.1", "5.1.2"].every(i => L(i, "both") === "cond" && L(i, "none") === "no") && ["7.1", "7.1.4"].every(i => L(i, "both") === "no"), "sofa table and engine disagree");
  [[2.5, 69, 137], [3, 57, 114], [4, 43, 86], [5, 34, 69], [6, 29, 57]].forEach(([m, a, b]) => { ok(Math.round(343 / 2 / m) === a && Math.round(343 / m) === b, "room resonance " + m); ok(t.split('"' + a + ' Hz", "' + b + ' Hz"').length === 3, "resonance row " + m); });
  ok((10 * Math.log10(100 / 60)).toFixed(1) === "2.2", "60 or 100 W"); }
/* 30.12.2026: power at 2, 3 and 4 m, against the formula printed on the page, worked out here without the engine */
{ const D0 = require("./data.js"), cat = require("../gear/catalog.json").items, W0 = (s, z, d, k) => 2.83 * 2.83 / 8 * Math.pow(10, (95 - 3 - s + k * Math.log2(d)) / 10);
  ok(D0.tables.power.length >= 150 && D0.tables.powertop.length >= 10, "too few comparable speakers");
  D0.tables.power.forEach(r => { const p = cat.find(x => x.id === r[8]), S = p.src[p.f.sens.s || 0] || p.src[0]; ok(S.k === "maker" && /^2\.83 V/.test(p.f.sens.c) && !p.f.sens.alt && p.f.znom, r[0] + ": not comparable"); ok(r[2] === p.f.sens.v && r[6] === S.u, r[0] + ": figure or source");
    [2, 3, 4].forEach((d, i) => ok(r[4][i][0] === K.watt(W0(r[2], r[3], d, 3)) && r[4][i][1] === K.watt(W0(r[2], r[3], d, 6)), r[0] + ": " + d + " m")); ok(r[5][1] === (r[3] <= 4 ? 4 : 8) && r[5][0] === K.watt(W0(r[2], r[3], 3, 6) * (r[3] <= 4 ? 2 : 1)), r[0] + ": rating"); }); }
const p = K.spl({ w: 50, s: 88, d: 3, v: "mid" }), w = K.spl({ w: p.wsafe, s: 88, d: 3, v: "mid" }); ok(Math.abs(w.lo - w.need) < .01, "watts needed give the level needed"); ok(K.spl({ w: 100, s: 88, d: 3 }).lo - p.lo > 3 && K.spl({ w: 100, s: 88, d: 3 }).lo - p.lo < 3.02, "double power = 3 dB");
ok(JSON.stringify(Object.keys(K.U.en).sort()) === JSON.stringify(Object.keys(K.U.es).sort()), "calc texts EN = ES");

/* Partial data is never shown as complete (Ash, 29.12.2026): "no" only where the source counts the sockets, and the slim list keeps that flag. */
const cat = {}; C.items.forEach(p => cat[p.brand + " " + p.model] = p); const cnt = (p, k) => !!p.f.full && p.f.full.v.includes(k), got = (p, k, x) => ((p.f[k] || {}).v || []).includes(x) ? "yes" : cnt(p, k) ? "no" : "nv";
G.tables.phono.forEach(r => ok(r[2] === got(cat[r[0]], "inputs", "phono") && r[3] === got(cat[r[0]], "inputs", "phono_mc"), "phono table " + r[0])); G.tables.subout.forEach(r => ok(r[1] === got(cat[r[0]], "outputs", "sub") && r[2] === got(cat[r[0]], "outputs", "pre"), "sub table " + r[0]));
amps.filter(p => p.type === "amp").forEach(p => { const c = C.items.find(x => x.id === p.id); ok(E.full(p, "outputs") === cnt(c, "outputs"), "slim list lost the completeness of " + p.id); subs.slice(0, 40).forEach(b => ok(cnt(c, "outputs") || !E.subTo(p, b).findings.some(f => f.code === "sub_no_out"), "says no output on partial data: " + p.id)); });
[["turntable-no-phono", "inputs"], ["sub-no-output", "outputs"], ["sub-speaker-level", "outputs"]].forEach(x => { const b = all.find(y => y.id === x[0]); ok(b && cnt(C.items.find(p => p.id === b.q.box), x[1]), x[0] + ": the title says the socket is missing, the source does not"); });

const pub = path.join(R, "public"), built = fs.existsSync(path.join(pub, "sitemap-audio.xml")); if (!built) console.log("NOTE: public/ holds no growth pages, page checks skipped. Run python3 -m webgen.build first.");
if (built) {
  const has = u => { const f = path.join(pub, u.split(/[?#]/)[0]); return fs.existsSync(f + ".html") || fs.existsSync(f) || fs.existsSync(path.join(f, "index.html")); }, locs = [...read("public/sitemap-audio.xml").matchAll(/<loc>https:\/\/dealim\.net([^<]+)/g)].map(x => x[1]);
  ok(locs.length >= 46, "sitemap-audio"); ["en", "es"].forEach(L => ["/audio-setup", L === "en" ? "/audio/build-a-system" : "/audio/montar-un-sistema"].forEach(u => ok(read("public/" + L + u + ".html").includes(L === "en" ? "/en/audio/how-many-watts-for-my-speakers" : "/es/audio/cuantos-vatios-necesitan-mis-altavoces"), "no internal link from /" + L + u))); ok(/sitemap-audio\.xml/.test(read("public/robots.txt")) && /no-transform/.test(read("public/_headers")), "robots, headers"); const titles = {}, descs = {};
  locs.forEach(u => {
    ok(has(u), "in sitemap, not built: " + u); const h = read("public" + u + ".html"), t = h.match(/<title>([^<]*)/)[1], d = h.match(/name="description" content="([^"]*)/)[1], L = u.slice(1, 3);
    ok(h.includes(`rel="canonical" href="https://dealim.net${u}"`), "canonical " + u); ok((h.match(/<h1/g) || []).length === 1, "h1 " + u); ok(!titles[t] && !descs[d], "same title or description: " + u); titles[t] = descs[d] = 1;
    const o = L === "en" ? "es" : "en", a = h.match(new RegExp(`hreflang="${o}" href="https://dealim\\.net([^"]+)"`)); ok(a && locs.includes(a[1]), "hreflang " + u); ok(read("public" + a[1] + ".html").includes(`hreflang="${L}" href="https://dealim.net${u}"`), "hreflang not returned " + u);
    [...h.matchAll(/<script type="application\/ld\+json">(.*?)<\/script>/gs)].forEach(x => ok(JSON.parse(x[1]), "json-ld " + u));
  });
  const mine = locs.filter(u => /data-calc=|class="gsc"|id="gek"|slot=art_/.test(read("public" + u + ".html"))); ok(mine.length >= 16, "growth pages " + mine.length);
  mine.forEach(u => { const h = read("public" + u + ".html"), b = h.slice(h.indexOf('class="gh"'), h.lastIndexOf('class="gl"')); ok(!/\{[a-z]\w*\}/.test(b.replace(/<script.*?<\/script>/gs, "").replace(/<style.*?<\/style>/gs, "")), "unfilled text " + u); ok(!/aliexpress|s\.click|amazon\.|admitad/i.test(b), "shop link " + u); [...b.matchAll(/href="(\/[^"]+)"/g)].forEach(x => ok(has(x[1].replace(/&amp;/g, "&")), u + " links to " + x[1])); });
  ["en", "es"].forEach(L => K.KINDS.forEach(k => { const h = read(`public/${L}/audio/w/${k}.html`); ok(/name="robots" content="noindex"/.test(h) && h.includes("ref=aud_embed_" + k) && !/fonts\.g|cloudflareinsights|\/ev\//.test(h), "widget " + L + k); ok(has(`/ev/${L}-calc-${k}`), "event page"); }));
}
{ const cat = JSON.parse(read("gear/catalog.json")).items, t = require("./data.js").tables.models, want = { "kef-r3-meta": [87, 4, 3.2, 15, 180], "focal-aria-evo-x-n2": [91.5, 8, 2.9, 40, 250], "monitor-audio-silver-100-8g": [87, 8, 3.7, 50, 200], "bowers-wilkins-606-s3": [88, 8, 3.7, 30, 120] };      // the four speaker pages: typed figures = catalogue, two or three amplifiers in each case, none of them held back
  ok(Object.keys(t).length === 4, "the pilot is four speakers"); for (const [i, w] of Object.entries(want)) { const c = cat.find(p => p.id === i).f; ok([c.sens.v, c.znom.v, c.zmin.v, ...c.ampw.v].join() === w.join(), "figures of " + i); for (const l of ["en", "es"]) t[i][l].forEach(r => { ok(r.picks.length > 1 && r.picks.length < 4, `${i} ${l} ${r.b}: ${r.picks.length} amplifiers`); r.picks.forEach(y => ok(y.price <= r.b && y.level && y.load && y.id !== "wiim-vibelink-amp" && !(i === "focal-aria-evo-x-n2" && y.ok), i + " " + y.id)); }); } }
{ const A = C.items.filter(p => p.type === "speaker" && p.f.znom && p.f.znom.v === 8 && p.f.zmin && p.status !== "quarantine"), D = require("./data.js"), m = D.tables.min8;      // the 8-ohm count (1.1.2027): same models and figures as the catalogue, the groups add up, nothing above the label
  ok(m.length === D.n.m8n && m.length >= 60 && m.length <= A.length && D.tables.min8bins.reduce((s, b) => s + b[2], 0) === m.length, "8-ohm count"); ok(D.n.m8b === m.filter(r => r[1] < 6.4).length && D.n.m8f === m.filter(r => r[1] < 4).length, "8-ohm shares");
  m.forEach(r => ok(r[1] > 1 && r[1] <= 8 && /^https:/.test(r[4]) && A.some(p => p.brand + " " + p.model === r[0] && p.f.zmin.v === r[1]), "minimum of " + r[0])); }
console.log("growth:", n, "checks, ok");
