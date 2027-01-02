/* Everything growth/pages.py needs from the engine, computed at build time (29.12.2026): node growth/data.js → one JSON.
   lite = the slim model list for the small calculators; tables = our own data for the pages. No figure on those pages is typed by hand. */
"use strict";
const fs = require("fs"), path = require("path"), E = require("../gear/engine.js"), T = require("../gear/i18n.js"), C = require("../gear/catalog.json"), K = require("./calc.js"), S = require("./scenarios.js");
/* Complete or only "seen" (29.12.2026): a list of sockets is complete only when the source counts them (field "full", see gear/README.md). An empty list without it is a gap in our data, and a socket that is not in a partial list is "not verified", never "no". */
const full = (p, k) => !!p.f.full && p.f.full.v.indexOf(k) > -1, clean = p => p.f.outputs && !p.f.outputs.v.length && !full(p, "outputs") ? Object.assign({}, p, { f: Object.assign({}, p.f, { outputs: undefined }) }) : p;
const I = C.items.filter(p => p.status !== "quarantine" && S.HOLD.indexOf(p.id) < 0).map(clean), v = (p, k) => p.f[k] ? p.f[k].v : null, nm = p => p.brand + " " + p.model, has = (p, k, x) => (v(p, k) || []).indexOf(x) > -1;
const by = (a, b) => nm(a).toLowerCase() < nm(b).toLowerCase() ? -1 : 1, src = (p, k) => { const s = p.src[(p.f[k] || {}).s || 0] || p.src[0]; return [s.u, s.d]; };
const inBox = p => p.type === "avr" || p.type === "amp" && !/^(pre|proc|power)$/.test(p.kind || "");      // it has inputs and speaker terminals
const sock = (p, k, x) => has(p, k, x) ? "yes" : full(p, k) ? "no" : "nv";

/* slim list: only what E.drive, E.crossover, E.subTo, E.subFit and E.compare read */
const KEEP = { speaker: ["sens", "znom", "zmin", "fr", "ampw", "compat", "epdr", "phase", "dim"], amp: ["w8", "w6", "w4", "w2", "minload", "outputs", "full"], avr: ["w8", "w6", "w4", "minload", "amps", "subs"], sub: ["fr", "rms", "drv", "inputs", "box", "dim"] }, PR = ["price", "price_eu", "price_uk"], COND = { sens: 1, fr: 1, w8: 1, w6: 1, w4: 1, minload: 1 };
const items = I.filter(p => KEEP[p.type]).map(p => {
  const o = { id: p.id, brand: p.brand, model: p.model, type: p.type, src: [{ u: p.src[0].u, d: p.src[0].d }], f: {} }; if (p.role) o.role = p.role; if (p.kind) o.kind = p.kind; if (p.one) o.one = p.one;
  KEEP[p.type].concat(PR).forEach(k => { const x = p.f[k]; if (!x) return; const y = o.f[k] = { v: x.v }; if (COND[k] && x.c) y.c = x.c; if (x.alt) y.alt = x.alt.map(a => ({ v: a.v, c: a.c })); if (/^price/.test(k)) { y.u = x.u; y.m = x.m; if (x.c) y.c = x.c; } }); return o;
}).filter(o => Object.keys(o.f).length);
const CODES = Object.keys(T.en.code).filter(k => /^(z_|w_|pow4|load_|level_|sens_|sub_|cmp_|needs_power)/.test(k)), cut = L => ({ code: Object.fromEntries(CODES.map(k => [k, T[L].code[k]])), why: T[L].why, gap: T[L].gap, lay: T[L].lay, lv: T[L].lv });
const fx = JSON.parse(fs.readFileSync(path.join(__dirname, "../data/fx.json"), "utf8"));

/* Amplifier power per speaker at 2, 3 and 4 m (30.12.2026). Only rows that can be compared: the maker's own page, sensitivity at 2.83 V / 1 m, no conflicting or in-room figure, nominal impedance published. The engine's own formula, both ends of its room range. */
const POWER = I.filter(p => p.type === "speaker" && /^(bookshelf|tower)$/.test(p.role) && p.f.sens && !p.f.sens.alt && /^2\.83 V/.test(p.f.sens.c || "") && !/in-room|not stated|not read/.test(p.f.sens.c) && (p.src[p.f.sens.s || 0] || p.src[0]).k === "maker" && v(p, "znom"));
const need = (p, d) => { const L = E.level(p, 50, d), w = x => 50 * Math.pow(10, (E.NEED.mid - x) / 10); return [w(L.hi), w(L.lo)]; };
const PICK = ["harbeth-p3esr-xd2", "dynaudio-evoke-10", "kef-ls50-meta", "kef-q1-meta", "elac-debut-3-0-db63", "wharfedale-diamond-12-0i", "monitor-audio-silver-300-8g", "svs-prime-pinnacle", "kef-q11-meta", "jbl-stage-260f", "fyne-audio-f501", "magnat-signature-607", "fyne-audio-f703", "fyne-audio-f1-12"];
/* [name, role, dB, ohm, [[2 m],[3 m],[4 m]] in watts at 8 ohm, rating to look for at 3 m: [watts, into ohm], source, day, id] */
const power = POWER.sort((a, b) => v(a, "sens") - v(b, "sens") || by(a, b)).map(p => { const z4 = v(p, "znom") <= 4, s3 = need(p, 3)[1]; return [nm(p), p.role, v(p, "sens"), v(p, "znom"), [2, 3, 4].map(d => need(p, d).map(K.watt)), z4 ? [K.watt(s3 * 2), 4] : [K.watt(s3), 8], ...src(p, "sens"), p.id]; });

/* tables */
const sens = [82, 85, 88, 91, 94, 97], dist = [2, 3, 4, 5], spk = I.filter(p => p.type === "speaker" && /^(bookshelf|tower)$/.test(p.role) && v(p, "sens")).map(p => v(p, "sens")).sort((a, b) => a - b), q = x => spk[Math.floor(x * (spk.length - 1))];
const measured = c => /-6/.test(c || "") ? "6" : /3 dB/.test(c || "") && !/not stated|not read/.test(c) ? "3" : "";
const boxes = I.filter(inBox), low = I.filter(p => (p.type === "amp" || p.type === "avr") && !/^(pre|proc)$/.test(p.kind || "")), z = I.filter(p => p.type === "speaker" && v(p, "znom")), dip = z.filter(p => v(p, "znom") >= 6 && v(p, "zmin"));
const tables = {
  power, powertop: power.filter(r => PICK.indexOf(r[8]) > -1),
  watts: sens.map(s => [s, ...dist.map(d => { const r = K.spl({ w: 50, s, d, v: "mid" }); return [K.watt(r.wmin), K.watt(r.wsafe)]; })]),
  ohm4: low.filter(p => v(p, "w4") || v(p, "minload") && v(p, "minload") <= 4).sort(by).map(p => [nm(p), p.type, v(p, "w8"), v(p, "w4"), v(p, "minload"), ...src(p, v(p, "w4") ? "w4" : "minload")]),
  cross: I.filter(p => p.type === "speaker" && /^(bookshelf|tower|center)$/.test(p.role) && v(p, "fr")).sort(by).map(p => { const c = E.crossover(p); return [nm(p), p.role, c.from, measured(c.cond), c.hz, ...src(p, "fr")]; }),
  phono: boxes.filter(p => has(p, "inputs", "phono") || has(p, "inputs", "phono_mc")).sort(by).map(p => [nm(p), p.type, sock(p, "inputs", "phono"), sock(p, "inputs", "phono_mc"), ...src(p, "inputs")]),
  ttline: I.filter(p => p.type === "turntable" && has(p, "outputs", "line")).sort(by).map(p => [nm(p), ...src(p, "outputs")]),
  subout: boxes.filter(p => p.type === "amp" && (has(p, "outputs", "sub") || has(p, "outputs", "pre"))).sort(by).map(p => [nm(p), sock(p, "outputs", "sub"), sock(p, "outputs", "pre"), ...src(p, "outputs")]),
  subhigh: I.filter(p => p.type === "sub" && has(p, "inputs", "speaker")).sort(by).map(p => [nm(p), ...src(p, "inputs")]),
  twosubs: I.filter(p => p.type === "avr" && v(p, "subs") >= 2).sort(by).map(p => [nm(p), v(p, "subs"), v(p, "subout") || "", ...src(p, "subs")]),
};
/* Printed "8 ohm" against the published minimum (1.1.2027, Ash). Limit of the label: 80% of the nominal value (IEC 60268-5). It says something about the label only, never about what an amplifier can deliver. */
const dipOf = o => I.filter(p => p.type === "speaker" && v(p, "znom") === o && typeof v(p, "zmin") === "number").sort((a, b) => v(a, "zmin") - v(b, "zmin") || by(a, b)), M8 = dipOf(8), M4 = dipOf(4), zm = p => v(p, "zmin"), under = (a, x) => a.filter(p => zm(p) < x).length;
tables.min8 = M8.map(p => [nm(p), zm(p), Math.round(zm(p) / 8 * 100), (p.src[p.f.zmin.s || 0] || p.src[0]).k === "maker", ...src(p, "zmin")]);
tables.min8bins = [[0, 3], [3, 4], [4, 5], [5, 6], [6, 6.4], [6.4, 99]].map(b => [...b, M8.filter(p => zm(p) >= b[0] && zm(p) < b[1]).length]);
/* Worked matches for the amplifier page (31.12.2026), by the same function as the tool: [speaker, id, {z, zm, w, wm}, [[amplifier, technical match, confidence, price, id]...], source, day] */
const MATCH = ["kef-ls50-meta", "kef-r3-meta", "dynaudio-emit-20", "bowers-wilkins-606-s3", "monitor-audio-silver-100-8g", "focal-aria-evo-x-n2"], byId = i => I.find(p => p.id === i);
const match = (cur, country) => MATCH.map(byId).filter(Boolean).map(p => { const r = E.ampFor({ items: I }, { spk: p, cur, country, fx: { EUR: fx.EUR, GBP: fx.GBP }, own: {}, budget: 1500, dist: 3, loud: "mid" }); return [nm(p), p.id, r.spec, r.picks.map(y => [nm(y.p), Math.round(y.fit), y.conf.level, Math.round(y.x.v), y.p.id, y.verdict]), ...src(p, v(p, "zmin") ? "zmin" : "znom")]; });
tables.match = { en: match("GBP", "GB"), es: match("EUR", "ES") };
/* GEO pilot: four speakers, three cases per market (31.12.2026). HELD: published power holds for one input only, still being checked, so it is not printed on these pages */
const MODELS = ["kef-r3-meta", "focal-aria-evo-x-n2", "monitor-audio-silver-100-8g", "bowers-wilkins-606-s3"], HELD = ["wiim-vibelink-amp"], CASES = { en: ["US", "USD", [[750, 2, "low"], [1000, 3, "mid"], [2500, 4, "high"]]], es: ["ES", "EUR", [[500, 2, "low"], [1000, 3, "mid"], [2000, 4, "high"]]] };
tables.models = Object.fromEntries(MODELS.map(i => [i, Object.fromEntries(Object.entries(CASES).map(([l, [country, cur, cs]]) => [l, cs.map(([b, d, loud]) => ({ b, d, loud, link: `sp=${i}&b=${b}&c=${cur}&co=${country}&m=${d}&v=${loud}`,
  picks: E.ampFor({ items: I.filter(p => HELD.indexOf(p.id) < 0) }, { spk: byId(i), cur, country, fx: { EUR: fx.EUR, GBP: fx.GBP }, own: {}, budget: b, dist: d, loud }).picks.map(y => { const z = y.notes.find(k => /^level_/.test(k.code)), o = y.notes.find(k => /^(z_low_|load_)/.test(k.code)); return { id: y.p.id, name: nm(y.p), fit: Math.round(y.fit), conf: y.conf.level, price: Math.round(y.x.v), day: y.x.d, est: y.x.kind === "est", ok: y.verdict === "ok", level: z && z.code, lo: z && z.data.lo, hi: z && z.data.hi, need: z && z.data.need, load: o && o.code, w8: v(y.p, "w8"), w4: v(y.p, "w4"), src: src(y.p, "w8") }; }) }))]))]));
const cnt = t => I.filter(p => p.type === t).length;
const n = { cspk: cnt("speaker"), camp: cnt("amp"), cavr: cnt("avr"), csub: cnt("sub"), cbar: cnt("soundbar"), spk: spk.length, s10: q(.1), s50: q(.5), s90: q(.9), pw: power.length, pwb: new Set(POWER.map(p => p.brand)).size, sx: Math.round(Math.pow(10, (q(.9) - q(.1)) / 10)), ohm4: tables.ohm4.length, ohm4avr: tables.ohm4.filter(x => x[1] === "avr").length, avr: I.filter(p => p.type === "avr").length, z: z.length, z4: z.filter(p => v(p, "znom") <= 4).length, dip: dip.length, dipn: dip.filter(p => v(p, "zmin") < 3.6).length,
  m8n: M8.length, m8b: under(M8, 6.4), m8bp: Math.round(under(M8, 6.4) / M8.length * 100), m8f: under(M8, 4), m8fp: Math.round(under(M8, 4) / M8.length * 100), m8med: zm(M8[Math.floor(M8.length / 2)]), m8min: zm(M8[0]), m8medes: String(zm(M8[Math.floor(M8.length / 2)])).replace(".", ","), m8mines: String(zm(M8[0])).replace(".", ","), m8br: new Set(M8.map(p => p.brand)).size, m8old: M8.filter(p => p.old).length, m8cur: M8.filter(p => !p.old).length, m8curb: under(M8.filter(p => !p.old), 6.4), m8curf: under(M8.filter(p => !p.old), 4), m8front: M8.filter(p => /^(tower|bookshelf)$/.test(p.role)).length, m8rest: M8.filter(p => !/^(tower|bookshelf)$/.test(p.role)).length, m8shop: tables.min8.filter(r => !r[3]).length, m4n: M4.length, m4b: under(M4, 3.2),
  cross: tables.cross.length, phono: tables.phono.length, phonoall: boxes.filter(p => v(p, "inputs")).length, mc: tables.phono.filter(x => x[3] === "yes").length, ttline: tables.ttline.length, ttall: I.filter(p => p.type === "turntable" && v(p, "outputs")).length,
  subout: tables.subout.filter(x => x[1] === "yes").length, preonly: tables.subout.filter(x => x[1] !== "yes").length, outall: boxes.filter(p => p.type === "amp" && v(p, "outputs")).length, subhigh: tables.subhigh.length, twosubs: tables.twosubs.length, own: tables.twosubs.filter(x => x[2] === "own").length, same: tables.twosubs.filter(x => x[2] === "same").length };
module.exports = { clean, items, tables, n, codes: CODES, text: { en: cut("en"), es: cut("es") } };
if (require.main === module) console.log(JSON.stringify({ n, tables, scenarios: S.all(true), day: fx.day, lite: { items, t: { en: cut("en"), es: cut("es") }, fx: { EUR: fx.EUR, GBP: fx.GBP } } }));
