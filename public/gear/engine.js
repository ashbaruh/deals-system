/* Audio decision engine (28.12.2026). Plain rules, no AI, no network: the same file runs in the visitor's browser and in Node tests.
   Every answer carries a verdict: "no" (proven mismatch), "need" (works with extra gear), "cond" (depends on something stated),
   "unk" (a fact is missing), "ok". Texts live in gear/i18n.js; this file returns codes and numbers only.
   Money: only shop prices with currency, market and date. There is no commission field here, and none may be added. */
(function (root, make) { if (typeof module === "object" && module.exports) module.exports = make(); else root.GearEngine = make(); })(typeof self !== "undefined" ? self : this, function () {
"use strict";
var ORDER = { no: 4, need: 3, unk: 2, cond: 1, ok: 0 };
function val(p, k) { return p && p.f && p.f[k] ? p.f[k].v : null; }
function cond(p, k) { return p && p.f && p.f[k] ? p.f[k].c || "" : ""; }
function has(p, k, x) { var v = val(p, k); return !!v && v.indexOf(x) > -1; }
function known(p, k) { return val(p, k) != null; }
/* A socket that is not in a list is really absent only when the source counts them (field "full") or the visitor ticked them himself. Otherwise it is only "not seen", and no sentence may say that it is missing. */
function full(p, k) { return !!p && (!!p.custom || (val(p, "full") || []).indexOf(k) > -1); }
function f(code, level, data, src) { return { code: code, level: level, data: data || {}, src: src || null }; }
function worst(a) { return a.reduce(function (w, x) { return ORDER[x.level] > ORDER[w] ? x.level : w; }, "ok"); }
function src(p, k) { var i = p && p.f && p.f[k] ? p.f[k].s || 0 : 0; return p && p.src && p.src[i] ? p.src[i] : null; }
function log10(x) { return Math.log(x) / Math.LN10; }
function round(x) { return Math.round(x); }

/* ---- mains (29.12.2026: a 120 V receiver was recommended in Spain) ----
   Household voltage and frequency per country, IEC World Plugs. 0 = both voltages exist in the country. The country is always asked, never taken from language or currency. */
var GRID = { US: [120, 60], CA: [120, 60], MX: [127, 60], PR: [120, 60], CR: [120, 60], PA: [120, 60], GT: [120, 60], HN: [120, 60], SV: [120, 60], NI: [120, 60], CO: [110, 60], EC: [120, 60], VE: [120, 60], DO: [120, 60], CU: [110, 60], JP: [100, 50], TW: [110, 60],
  ES: [230, 50], PT: [230, 50], FR: [230, 50], DE: [230, 50], IT: [230, 50], NL: [230, 50], BE: [230, 50], LU: [230, 50], AT: [230, 50], IE: [230, 50], FI: [230, 50], GR: [230, 50], EE: [230, 50], LV: [230, 50], LT: [230, 50], SK: [230, 50], SI: [230, 50], HR: [230, 50], MT: [230, 50], CY: [230, 50], DK: [230, 50], SE: [230, 50], PL: [230, 50], CZ: [230, 50], HU: [230, 50], RO: [230, 50], BG: [230, 50], GB: [230, 50], NO: [230, 50], CH: [230, 50], IS: [230, 50], UA: [230, 50], RS: [230, 50], TR: [230, 50], IL: [230, 50],
  AE: [240, 50], SA: [230, 60], ZA: [230, 50], MA: [220, 50], IN: [230, 50], CN: [220, 50], HK: [220, 50], SG: [230, 50], MY: [240, 50], TH: [220, 50], ID: [230, 50], PH: [220, 60], KR: [220, 60], AU: [230, 50], NZ: [230, 50], AR: [220, 50], CL: [220, 50], PE: [220, 60], UY: [220, 50], PY: [220, 50], BO: [230, 50], BR: [0, 60] };
var EU = "ES PT FR DE IT NL BE LU AT IE FI GR EE LV LT SK SI HR MT CY DK SE PL CZ HU RO BG".split(" ");
function grid(c) { var g = GRID[c]; return g ? { v: g[0], hz: g[1], low: g[0] > 0 && g[0] < 150, mixed: !g[0] } : null; }
var MARKET = { US: "US", UK: "GB", ES: "ES", DE: "DE", EU: "EU", "EU launch price": "EU" };
function home(m, c) { var k = MARKET[m]; return !!c && (k === c || k === "EU" && EU.indexOf(c) > -1); }
function lowMarket(m) { return m === "US" ? true : MARKET[m] ? false : null; }                  // null: a shop that sends the plug you choose
var PLUGGED = { amp: 1, avr: 1, soundbar: 1, active: 1, sub: 1, dac: 1, streamer: 1, phono: 1, turntable: 1, tv: 1, projector: 1, player: 1 };
function near(m, g) { return m === "120" ? g.v !== 120 : g.hz !== 50; }      // same class, not the same figure: 100, 110 and 127 V countries, or 60 Hz with 220 V
function far(g) { return g.low && g.v < 108; }                                                // Japan, 100 V: a 120 V unit is more than 10% away
function markets(p) { return ["price", "price_eu", "price_uk"].map(function (k) { return p.f[k]; }).filter(Boolean); }
function mains(p, c) {                              // null: nothing to plug in, or the visitor's own typed-in unit
  if (!p || p.generic || p.custom || !PLUGGED[p.type]) return null;
  var m = val(p, "mains"), g = grid(c), s = src(p, "mains"), ms = markets(p).map(function (x) { return x.m; }), d = { c: c || "", v: g ? g.v : 0, hz: g ? g.hz : 0, note: cond(p, "mains") };
  if (m === "uni") return f("mains_uni", "ok", d, s);
  if (!g) return m === "120" || m === "230" ? f("mains_ask", "cond", d, s) : f("mains_ask", "cond", d);
  if (m === "sel") return f("mains_sel", "cond", d, s);
  if (g.mixed) return f("mains_mixed", "cond", d);
  if (m === "reg") return far(g) && !/\b100\b/.test(d.note) ? f("mains_ver2", "unk", d, s) : f("mains_reg", "cond", d, s);
  if (m === "120" || m === "230") {
    if ((m === "120") === g.low) return near(m, g) ? f("mains_near", "cond", { c: d.c, v: d.v, hz: d.hz, m: m }, s) : f("mains_ok", "ok", d, s);
    if (!far(g) && ms.some(function (x) { return lowMarket(x) === g.low; })) return f("mains_ver", "cond", d, s);
    return /\bversion\b/.test(d.note) ? f("mains_ver2", "unk", d, s) : f("mains_no", "no", { c: d.c, v: d.v, hz: d.hz, m: m }, s);
  }
  if (ms.some(function (x) { return home(x, c); })) return f("mains_home", "cond", d);
  if (ms.some(function (x) { return lowMarket(x) === g.low; })) return far(g) ? f("mains_near", "cond", { c: d.c, v: d.v, hz: d.hz, m: "120" }) : f("mains_same", "cond", d);
  if (val(p, "psu") === "external" || ms.length && ms.every(function (x) { return lowMarket(x) === null; })) return f("mains_psu", "cond", d);
  return ms.length ? f("mains_other", "unk", d) : f("mains_unk", "unk", d);
}
function plugOk(p, c) {                             // may it be recommended? A known mismatch never; "not verified" may, with a note (Ash, 29.12.2026)
  var m = mains(p, c), g = grid(c), v = val(p, "mains"); if (!m) return true;
  if (m.code === "mains_ask" && (v === "120" || markets(p).length && markets(p).every(function (x) { return lowMarket(x.m) === true; }))) return false;      // no country given: a 120 V unit is the one that gets destroyed in the wrong socket
  if (g && (m.code === "mains_near" && far(g) || g.mixed && (v === "120" || v === "230"))) return false;      // Japan and Brazil
  return m.level !== "no" && m.code !== "mains_ver2" && !(m.code === "mains_other" && !v && g && !g.low && markets(p).every(function (x) { return lowMarket(x.m) === true; }));      // sold only in 120 V shops, for a 230 V home: too likely to be the wrong version
}

/* ---- level at the seat ----
   Makers' sensitivity (2.83 V / 1 m) + amplifier voltage, two speakers playing, loss with distance between 3 dB (reflective room) and 6 dB
   (open air) per doubling. It is a range on purpose. All sensitivity figures on file are used: the spread widens the range. */
var NEED = { low: 85, mid: 95, high: 102 };        // peaks at the seat, dB: evening, lively, cinema-like
function sensRange(sp) {
  var s = sp && sp.f && sp.f.sens; if (!s) return null;
  var all = [s].concat(s.alt || []), z = val(sp, "znom"), lo = 1e9, hi = -1e9, vague = false;
  all.forEach(function (x) {
    var v = x.v, c = x.c || "", a = 0, b = 0;
    if (/2\.0 V/.test(c)) a = b = 20 * log10(2.83 / 2);                              // measured with 2 V
    else if (/^1 W \/ 1 m(?! at)/.test(c)) { if (z) a = b = 10 * log10(8 / z); else { vague = true; b = 3; } }      // one watt is 2.83 V only into 8 ohm: into 4 ohm 2.83 V is two watts, 3 dB more
    else if (/1 W \/ 1 m at 4 ohm/.test(c)) a = b = 0;                               // maker's note equals 2.83 V into 4 ohm in its own table
    else if (/in-room/.test(c)) { a = -8; b = -2; vague = true; }        // a room adds level: independent free-field measurements land up to 8 dB below such figures
    else if (/impedance not stated|voltage not stated|condition not/.test(c)) { vague = true; b = 0; a = -1.5; }
    lo = Math.min(lo, v + a); hi = Math.max(hi, v + b);
  });
  return { lo: lo, hi: hi, vague: vague, conflict: all.length > 1, values: all };
}
function loss(room) {                               // dB per doubling of distance, [least, most]. Bare closed rooms keep the sound in, open or furnished ones lose it. Rules of thumb, not a measurement.
  var o = room && room.open, s = room && room.soft; return [o === "yes" && s === "yes" ? 4.5 : o === "yes" || s === "yes" ? 4 : 3, o === "no" && s === "no" ? 4.5 : 6];
}
function level(sp, watts8, dist, room, n) {            // n = speakers of this group that play together; two add 3 dB, a centre stands alone
  var s = sensRange(sp); if (!s || !watts8 || !dist) return null;
  var g = 10 * log10(watts8 * 8 / (2.83 * 2.83)), d = Math.log(Math.max(dist, 1)) / Math.LN2, k = loss(room);
  var two = n === 1 ? 0 : 3; return { lo: s.lo + g + two - k[1] * d, hi: s.hi + g + two - k[0] * d, sens: s, watts: watts8, dist: dist };
}
function ampPower(a) {                              // 8 ohm watts and how good that number is
  var w = val(a, "w8"); if (w) return { w: w, c: cond(a, "w8"), k: "w8" };
  var w6 = val(a, "w6"); if (w6) return { w: w6 * 6 / 8, c: cond(a, "w6"), k: "w6", est: true };
  return null;
}
function lowGap(a, z, low) {                       // dB by which the 8 ohm voltage may sag into this load when no figure for a low load is published: no more watts than into 8 ohm. It widens the range downwards; the upper end stays, so nobody is refused for it
  var h = low && !(z >= 4) ? 4 : z; if (!h || h >= 8 || val(a, "w4") || val(a, "w6") && h >= 6) return 0; return 10 * log10(8 / Math.max(h, 4));
}
function intoLoad(a, w, z, low) {                  // w = 8 ohm watts. An amplifier with a published 4 ohm rating that does not double cannot hold its 8 ohm voltage into a low load (output transformers, limited supplies).
  var w4 = val(a, "w4"), w6 = val(a, "w6"), h = low && !(z >= 4) ? 4 : z; if (!w4 && w6 && h >= 6 && h < 8) return Math.min(w, w6 * 6 / 8); if (!w4 || !h || h >= 8 || w4 >= 2 * w) return w;
  return w * Math.pow(w4 / (2 * w), h <= 4 ? 1 : Math.log(8 / h) / Math.LN2);      // 8 ohm watts with the same voltage; between 4 and 8 ohm in proportion
}
function noPower(a) { return a && (a.kind === "pre" || a.kind === "proc"); }
/* ---- THE TECHNICAL MATCH (31.12.2026) ----
   One function, drive(), judges an amplifier with a group of speakers. Building, upgrading, checking, "find me an amplifier" and the embedded calculators all call it, so no route can call a pair fine that another one refuses.
   A fact that decides (load, power, sensitivity) and is missing is never a match: the finding is "unk" and fit.block is set. Price is not known here at all. */
var DIP = .8, SLACK = .68;                          // IEC 60268-5 is about the LABEL of a speaker: its minimum may lie 20% under the nominal value. DIP only tells an ordinary dip from one the label hides. It proves nothing about the current an amplifier can deliver (31.12.2026)
function lowestLoad(a) {                            // the lowest nominal load the maker stands behind
  var m = val(a, "minload"), c = cond(a, "minload"); if (m) return { z: m, how: "manual", set: /impedance setting/.test(c), k: "minload" };
  if (val(a, "w2")) return { z: 2, how: "rated", k: "w2" }; if (val(a, "w4")) return { z: 4, how: "rated", k: "w4" }; if (val(a, "w6")) return { z: 6, how: "rated", k: "w6" };
  return val(a, "w8") && !/load not stated/.test(cond(a, "w8")) ? { z: 8, how: "rated", k: "w8" } : null;
}
function grip(a) {                                  // 0..1: how close the published 4 ohm power comes to double the 8 ohm power, the usual sign of current reserve. Unknown counts as the least published one, so a missing figure is never an advantage (1.1.2027)
  var w8 = val(a, "w8"), w4 = val(a, "w4"); return !w8 || !w4 ? 0 : clamp((w4 / w8 - 1.2) / .7) * (/not stated/.test(cond(a, "w4")) ? .6 : 1);
}
function loadCheck(a, sp) {                         // {f: findings, s: 0..1}
  var z = val(sp, "znom"), m = val(sp, "zmin"), l = lowestLoad(a), low = z && z <= 4 || m && m < 4.8, d = { z: z, zm: m }, out = [], s = 1, sr = src(sp, m ? "zmin" : "znom");
  if (known(sp, "compat") && !(z && z <= 4)) return { f: out, s: l ? .95 : .3 };       // the speaker's maker names the amplifier ratings it works with
  if (!z && !m) return { f: [f("z_unk", "unk", {})], s: .2 };
  if (!l) return { f: [f("z_low_unk", "unk", d, sr)], s: .2 };
  d.l = l.z; d.dp = m; var as = src(a, l.k), dip = m || z * DIP, r = dip / l.z, man = l.how === "manual";
  if (z && z < l.z) return man ? { f: [f("load_no_nom", "no", d, as)], s: 0 } : { f: [f("z_low_unk", "unk", d, sr)], s: .15 };      // the maker's own limit on the NOMINAL value is the only proven electrical mismatch
  if (r < SLACK && l.z > 4) return { f: [f("load_hard", "unk", d, sr)], s: .15 };       // the label fits, the dip is deep and nothing is known below 6 or 8 ohm: neither in nor out
  if (r < DIP - .005) { out.push(f("load_dip", "cond", d, sr)); s = (r < SLACK ? .3 : .42) + .22 * grip(a); }
  else if (!m && l.z > 4) { out.push(f("load_min_unk", "cond", d, sr)); s = .55; }         // "8 ohm" speakers often fall to 3-4 ohm; without the minimum an 8 ohm rating proves little
  else if (low) {
    if (m && m >= l.z) { out.push(f("z_low_cov", "ok", d, as)); s = .85 + .15 * grip(a); }
    else { out.push(man ? f("z_low_min", "ok", { z: z, zm: m, m: l.z }, as) : f("z_low_ok", "ok", { z: z, zm: m, w4: val(a, "w4") || val(a, "w2") }, as)); s = .7 + .3 * grip(a); }      // a nominal match; what happens in the dips is not documented
  }
  else if (!m && z < 8) s = .7 + .3 * grip(a);           // a 6 ohm label without a published minimum: the amplifier's 4 ohm figure counts here too, as for a 4 ohm label (Harbeth case, 1.1.2027)
  if (man && (low || m && m < 4.8)) out.push(val(a, "w4") ? f("pow4", "ok", { w4: val(a, "w4") }, src(a, "w4")) : f("pow4_unk", "cond", {}));      // allowed and powerful are two facts
  if (l.set && (low || z && z < 8)) { out.push(f("load_set", "cond", d, as)); s *= .9; }
  var e = val(sp, "epdr"), ph = val(sp, "phase"); if (e || ph) { var hard = e && e < l.z * .4; out.push(f(hard ? "load_phase" : "load_phase_ok", hard ? "cond" : "ok", { e: e || "–", ph: ph || "–" }, src(sp, e ? "epdr" : "phase"))); if (hard) s *= .7; }      // current demand from impedance curve and phase angle, only when a source gives it
  return { f: out, s: s };
}
function noPower(a) { return a && (a.kind === "pre" || a.kind === "proc"); }
var CRIT = { z_unk: 1, z_low_unk: 1, load_hard: 1, load_no_nom: 1, w_unk: 1, sens_unk: 1, w_low: 1 };
function drive(a, sp, dist, loud, room, n) {        // n = speakers in this group (1 for a centre), 2 when left out
  if (noPower(a)) return { verdict: "need", findings: [f("needs_power_amp", "need", {}, a.src && a.src[0])], level: null, fit: { score: 0, block: true, fail: false, short: false, codes: ["needs_power_amp"], why: [] } };
  var z = val(sp, "znom"), zm = val(sp, "zmin"), p = ampPower(a), need = NEED[loud || "mid"], d = dist || 3, L, lc = loadCheck(a, sp), out = lc.f, sR = .3, sW = .6, weak = p && /ONE channel|headline|condition not|load not stated/.test(p.c);
  var low = z && z <= 4 || zm && zm < 3.6 || !z && zm && zm < 4.8 && !known(sp, "compat");      // no nominal value: a 6 ohm speaker may dip to 4.8 (80%)
  if (!p) out.push(f("w_unk", "unk", {}));
  else if (!known(sp, "sens")) out.push(f("sens_unk", "unk", { w: p.w }));
  else {
    L = level(sp, intoLoad(a, p.w, z, low), d, room, n); L.low = !!low; var sag = lowGap(a, z, low), hiS = L.hi - sag; L.lo -= sag;      // hiS: for the score only. Without a figure for the load the match counts as the cautious case
    if (!dist) L.assumed = true;
    var data = { lo: round(L.lo), hi: round(L.hi), need: need, w: round(p.w), dist: d, assumed: !dist, usual: !loud, slo: round(L.sens.lo * 10) / 10, shi: round(L.sens.hi * 10) / 10, est: !!p.est };
    if (weak) data.weak = true;
    out.push(f(L.lo >= need ? "level_ok" : L.hi >= need + 1 ? "level_edge" : L.hi >= need ? "level_top" : "level_short", L.lo >= need ? "ok" : "cond", data, src(sp, "sens")));
    if (L.sens.conflict) out.push(f("sens_conflict", L.lo >= need === L.hi >= need ? "ok" : "cond", { values: L.sens.values.map(function (x) { return x.v; }), notes: L.sens.values.map(function (x) { return x.c; }) }, src(sp, "sens")));
    sR = L.lo >= need ? .75 + .25 * clamp((L.lo - need) / 6) : hiS >= need + 1 ? .25 + .35 * (hiS - need) / Math.max(1, hiS - L.lo) : hiS >= need ? .15 : .1; if (weak) sR = Math.max(.1, sR - .1);      // reserve counts up to 6 dB: more is not a better match
  }
  var r = val(sp, "ampw"); if (r && p) {
    var into = z && z <= 4 && val(a, "w4") ? Math.max(p.w, val(a, "w4")) : p.w;                       // a 4 ohm speaker's advice is met by the 4 ohm figure
    if (r[1] && p.w > r[1]) { out.push(f("w_over", "cond", { w: round(p.w), max: r[1] }, src(sp, "ampw"))); sW = p.w > 2 * r[1] ? .5 : .75; }
    else if (into < r[0] * .8) { out.push(f("w_low", "cond", { w: round(into), min: r[0] }, src(sp, "ampw"))); sW = 0; }      // clearly under what the maker asks for: not a match we may recommend
    else if (into < r[0]) { out.push(f("w_under", "cond", { w: round(into), min: r[0] }, src(sp, "ampw"))); sW = .45; } else sW = 1;
  }
  var crit = out.filter(function (x) { return CRIT[x.code]; }).map(function (x) { return x.code; }), sc = 100 * (.45 * lc.s + .4 * sR + .15 * sW);
  return { verdict: worst(out), findings: out, level: L || null, fit: { score: crit.length ? Math.min(sc, 35) : sc, block: crit.length > 0, fail: crit.some(function (c) { return /^load_no|^w_low$/.test(c); }), short: !!L && L.hi < need, codes: crit, why: proof(a, sp, dist, L, weak, low) } };
}
/* What the evidence behind a match lacks. It never touches the score of the match: a poorly documented pair is not a worse pair, only a less certain one. */
function proof(a, sp, dist, L, weak, low) {
  var o = [], ld = lowestLoad(a), m = val(sp, "zmin"); if (ld && m && m < ld.z) o.push("cf_dip"); if (low && !val(a, "w4")) o.push("cf_w4"); if (!known(sp, "zmin") && !known(sp, "compat")) o.push("cf_zmin"); if (L && (L.sens.vague || L.sens.conflict)) o.push("cf_sens"); if (weak) o.push("cf_power"); else if (!a.custom && ampPower(a) && !/THD|distortion|\d ?%/i.test(ampPower(a).c)) o.push("cf_cond"); if (val(a, "minload") == null) o.push("cf_rated"); if (!known(sp, "ampw")) o.push("cf_ampw"); if (!dist) o.push("cf_dist"); return o;
}
var PW = { cf_zmin: 1, cf_dip: 1, cf_w4: .5, cf_sens: 1, cf_power: 1, cf_cond: .5, cf_rated: .5, cf_ampw: .25, cf_dist: .5, cf_price: .5, cf_mains: .5, cf_unk: 2.5, cf_multi: .5, cf_sock: .5 };
function sure(why) { var u = why.filter(function (k, i) { return why.indexOf(k) === i; }), s = u.reduce(function (t, k) { return t + (PW[k] || 0); }, 0); return { level: s >= 2.5 ? "low" : s >= 1 ? "mid" : "high", why: u }; }
/* Many channels at once. Two-channel power is never multiplied by the number of channels. Without a figure for all channels we only test whether the speakers would still get enough with half the power. */
function multi(a, n, ds) {
  if (n < 3 || !ampPower(a)) return null; var p = ampPower(a), m = /(\d+) channels driven/.exec(p.c), all = /all channels driven/.test(p.c) || m && +m[1] >= n, d = { n: n, w: round(p.w) }, s = src(a, p.k);
  var hard = ds.some(function (x) { return x && x.level && x.level.low; });
  if (all) return hard && !/(^|\D)4 ohm/.test(p.c) ? f("mc_load", "cond", d, s) : f("mc_ok", "ok", d, s); if (/ONE channel/.test(p.c)) d.one = 1; var g = ds.filter(function (x) { return x && x.level; }), need = null; g.forEach(function (x) { var y = x.findings.filter(function (z) { return /^level_/.test(z.code); })[0]; if (y) need = need == null ? x.level.lo - 3 - y.data.need : Math.min(need, x.level.lo - 3 - y.data.need); });
  return f(need != null && g.length === ds.length && need >= 0 && !hard ? "mc_half" : "mc_unk", "cond", d, s);
}

/* ---- connections, always from an output to an input ---- */
function generic(type, spec) { return { id: "", brand: "", model: "", type: type, f: spec || {}, src: [], generic: true }; }
var SOUND = { soundbar: 1, active: 1, avr: 1, amp: 1, streamer: 1, dac: 1 };
function powerOnly(dst) { return dst.kind === "power" ? { verdict: "need", findings: [f("need_preamp", "need", {}, src(dst, "inputs"))], cable: "need_preamp" } : null; }
function headOut(p) { var o = val(p, "outputs"); var h = !!o && o.some(function (x) { return /^(headphone|hp\d+)$/.test(x); }); return h ? true : o && full(p, "outputs") ? false : null; }
function tvTo(tv, dst) {
  if (powerOnly(dst)) return powerOnly(dst);
  var o = val(tv, "outputs") || [], i = val(dst, "inputs") || [], out = [], unk = !known(tv, "outputs");
  var tvArc = o.indexOf("earc") > -1 ? "eARC" : o.indexOf("arc") > -1 ? "ARC" : "", dArc = i.indexOf("earc") > -1 ? "eARC" : i.indexOf("arc") > -1 ? "ARC" : "";
  var tvOpt = o.indexOf("optical") > -1, dOpt = i.indexOf("optical") > -1 || i.indexOf("optical_adapter") > -1;
  if (dArc && tvArc) out.push(f(dArc === "eARC" && tvArc === "eARC" ? "tv_earc" : "tv_arc", "ok", {}, src(dst, "inputs")));
  else if (dOpt && tvOpt) out.push(f(i.indexOf("optical") > -1 ? "tv_opt" : "tv_opt_adapter", "ok", {}, src(dst, "inputs")));
  else if (unk && (dArc || dOpt)) out.push(f("tv_check", "cond", { arc: dArc, opt: dOpt }, src(dst, "inputs")));
  else if (!dArc && !dOpt && known(dst, "inputs") && (i.indexOf("line") > -1 || i.indexOf("aux") > -1)) out.push(full(dst, "inputs") ? f("tv_need_dac", "need", { opt: tvOpt, unk: unk }, src(dst, "inputs")) : f("tv_dig_unk", "unk", {}, src(dst, "inputs")));
  else if (tvArc && !dArc && dOpt && !tvOpt) out.push(full(tv, "outputs") && full(dst, "inputs") ? f("tv_no_optical", "need", {}, src(tv, "outputs")) : f("tv_check", "cond", { arc: dArc, opt: dOpt }, src(dst, "inputs")));
  else if (dArc && !tvArc && tvOpt && !dOpt) out.push(full(tv, "outputs") && full(dst, "inputs") ? f("tv_no_arc", "need", {}, src(dst, "inputs")) : f("tv_check", "cond", { arc: dArc, opt: dOpt }, src(dst, "inputs")));
  else out.push(f("inputs_unk", "unk", {}));
  return { verdict: worst(out), findings: out, cable: out[0].code };
}
/* A film player and a projector: where the sound cable really goes. */
function playerTo(pl, dst) {
  if (powerOnly(dst)) return powerOnly(dst);
  var o = val(pl, "outputs") || [], i = val(dst, "inputs") || [], x;
  if (dst.type === "avr" || i.indexOf("hdmi") > -1) x = f("pl_hdmi", "ok", {}, src(pl, "outputs"));
  else if (o.indexOf("optical") > -1 && i.indexOf("optical") > -1) x = f("pl_opt", "ok", {}, src(pl, "outputs"));
  else if (i.indexOf("earc") > -1 || i.indexOf("arc") > -1) x = f("pl_via_tv", "cond", {}, src(dst, "inputs"));
  else if (o.indexOf("line") > -1 && i.indexOf("line") > -1) x = f("line_ok", "ok", {}, src(dst, "inputs"));
  else if (i.indexOf("line") > -1) x = full(dst, "inputs") && full(pl, "outputs") ? f("tv_need_dac", "need", {}, src(dst, "inputs")) : f("tv_dig_unk", "unk", {}, src(dst, "inputs"));
  else x = f("inputs_unk", "unk", {});
  return { verdict: x.level, findings: [x], cable: x.code };
}
function projTo(pj, dst) { if (dst.type !== "avr" && !powerOnly(dst) && (has(pj, "outputs", "earc") || has(pj, "outputs", "arc")) && (has(dst, "inputs", "earc") || has(dst, "inputs", "arc"))) return tvTo(pj, dst); var x = powerOnly(dst) ? f("need_preamp", "need", {}) : dst.type === "avr" ? f("pj_avr", "ok", {}) : f("pj_other", "cond", {}); return { verdict: x.level, findings: [x], cable: x.code }; }
/* Streamer, DAC or phono stage into the box: an analogue pair, or a digital cable both ends share. */
function srcTo(s, dst) {
  if (powerOnly(dst)) return powerOnly(dst);
  var o = val(s, "outputs"), i = val(dst, "inputs"), x, d = o && i ? ["usb", "optical", "coax"].filter(function (k) { return o.indexOf(k) > -1 && i.indexOf(k) > -1; })[0] : null, an = o && (o.indexOf("line") > -1 || o.indexOf("xlr") > -1);
  var li = i && (i.indexOf("line") > -1 || i.indexOf("aux") > -1), xl = o && i && o.indexOf("xlr") > -1 && i.indexOf("xlr") > -1;
  if (!o || !i) x = f("inputs_unk", "unk", {});
  else if (an && (li || xl)) x = f(xl && !li ? "xlr_ok" : "line_ok", "ok", {}, src(dst, "inputs"));
  else if (d) x = f("dig_ok", "ok", { k: d }, src(s, "outputs"));
  else if (!an && li) x = full(s, "outputs") && full(dst, "inputs") ? f("dig_need_dac", "need", {}, src(s, "outputs")) : f("dig_unk", "unk", {}, src(s, "outputs"));
  else x = full(dst, "inputs") && full(s, "outputs") ? f("line_none", "no", {}, src(dst, "inputs")) : f("line_unk", "unk", {}, src(dst, "inputs"));
  return { verdict: x.level, findings: [x], cable: x.code };
}
function cartTo(c, dst) {                           // cartridge type against the phono input that is there
  var i = val(dst, "inputs") || [], mm = i.indexOf("phono") > -1 || i.indexOf("phono_mm") > -1, mc = i.indexOf("phono_mc") > -1, d = val(c, "design");
  if (!mm && !mc || !d) return null;
  return d === "MC" ? mc ? f("cart_mc_ok", "ok", {}, src(dst, "inputs")) : f("cart_mc", full(dst, "inputs") ? "need" : "cond", {}, src(dst, "inputs")) : mm ? f("cart_mm_ok", "ok", {}, src(dst, "inputs")) : f("cart_mm_no", full(dst, "inputs") ? "need" : "cond", {}, src(dst, "inputs"));
}
function headTo(a, h) {
  var o = headOut(a), z = val(h, "znom"), x;
  if (o === null) x = f("hp_chk", "unk", {}); else if (!o) x = f("hp_none", "need", {}, src(a, "outputs"));
  else x = !z ? f("hp_unk", "cond", {}, src(a, "outputs")) : z >= 150 ? f("hp_high", "cond", { z: z }, src(h, "znom")) : f("hp_ok", "ok", { z: z }, src(h, "znom"));
  return { verdict: x.level, findings: [x] };
}
function ttTo(tt, dst) {                            // turntable
  if (powerOnly(dst)) return powerOnly(dst);
  var i = val(dst, "inputs") || [], built = has(tt, "outputs", "line"), out = [];
  if (i.indexOf("phono") > -1) out.push(f("tt_phono", "ok", {}, src(dst, "inputs")));
  else if (built) out.push(f("tt_line", "ok", {}, src(tt, "outputs")));
  else if (known(dst, "inputs") && (i.indexOf("line") > -1 || i.indexOf("aux") > -1)) out.push(full(dst, "inputs") ? f("tt_need_pre", "need", {}, src(dst, "inputs")) : f("tt_pho_unk", "unk", {}, src(dst, "inputs")));
  else out.push(f("inputs_unk", "unk", {}));
  return { verdict: worst(out), findings: out };
}
function spkTo(a, sp) {                             // what the box feeds -> loudspeaker
  if (sp.type === "headphone") return headTo(a, sp);
  if (sp.type === "active" && noPower(a)) { var lo = f("act_line", "ok", {}, src(a, "outputs")); return { verdict: "ok", findings: [lo] }; }
  if (sp.type === "active") return { verdict: "no", findings: [f("active_on_amp", "no", {}, src(sp, "inputs"))] };
  if (a.type === "dac" || a.type === "streamer" || a.type === "tv" || a.type === "phono" || a.type === "turntable") return { verdict: "need", findings: [f("passive_needs_amp", "need", {})] };
  if (a.type === "soundbar" || a.type === "active") return { verdict: "no", findings: [f("no_speaker_terminals", "no", {})] };
  return null;
}
/* Stereo amplifier inside a cinema system. A Pre Out is an OUTPUT: it never proves that the amplifier has a home-theatre bypass input. */
function hybrid(avr, a) {
  var out = [], pre = val(avr, "pre"), main = has(a, "inputs", "main_in"), line = has(a, "inputs", "line") || has(a, "inputs", "xlr");
  if (!known(avr, "pre")) out.push(f("hy_pre_unk", "unk", {}));
  else if (parseInt(pre, 10) < 2) out.push(f("hy_no_pre", "no", { pre: pre }, src(avr, "pre")));
  else out.push(f("hy_pre", "ok", { pre: pre }, src(avr, "pre")));
  if (main) out.push(f("hy_main", "ok", {}, src(a, "inputs")));
  else if (line) out.push(f("hy_line", "cond", {}, src(a, "inputs")));
  else out.push(f("inputs_unk", "unk", {}));
  if (has(a, "outputs", "pre") && !main) out.push(f("hy_preout_trap", "cond", {}, src(a, "outputs")));
  return { verdict: worst(out), findings: out };
}
function subFit(sub, q) {                           // size against room and volume: a rule of thumb, only from data we have
  var big = q && (q.open === "yes" || q.size === "l"), d = val(sub, "drv"), w = val(sub, "rms");
  return big && q.loud !== "low" && (d && d <= 8 || w && w <= 150) ? f("sub_small", "cond", { d: d || "", w: w || "" }, src(sub, d ? "drv" : "rms")) : null;
}
function subTo(box, sub) {
  var out = [], i = val(sub, "inputs");
  if (i && i.length === 1 && i[0] === "net") { var own = f(box.brand === sub.brand ? "sub_eco" : "sub_eco_no", box.brand === sub.brand ? "ok" : "no", { b: sub.brand }, src(sub, "inputs")); return { verdict: own.level, findings: [own] }; }
  if (box.type === "avr") {
    var n = val(box, "subs"); out.push(n ? f("sub_lfe", "ok", { n: n }, src(box, "subs")) : f("sub_lfe_unk", "cond", {}));
  } else if (box.type === "amp") {
    if (has(box, "outputs", "sub")) out.push(f("sub_out", "ok", {}, src(box, "outputs")));
    else if (has(box, "outputs", "pre")) out.push(f("sub_pre", "cond", {}, src(box, "outputs")));
    else if (i && i.indexOf("speaker") > -1) out.push(f("sub_high", "cond", {}, src(sub, "inputs")));
    else out.push(f(full(box, "outputs") ? "sub_no_out" : "sub_unk", full(box, "outputs") ? "need" : "unk", {}, src(box, "outputs")));
  } else if (box.type === "active") out.push(val(box, "sub_out") ? f("sub_out", "ok", {}, src(box, "sub_out")) : f("sub_unk", "unk", {}));
  else if (box.type === "soundbar") out.push(f("sub_bar", "no", {}));
  else out.push(f("sub_unk", "unk", {}));
  return { verdict: worst(out), findings: out };
}
/* Crossover: a starting point from the maker's -3/-6 dB figure, never a room prediction. */
function crossover(sp) {
  var r = val(sp, "fr"); if (!r) return null;
  var c = cond(sp, "fr"), six = /-6/.test(c) || /not stated|not read/.test(c), at = r[0] * (six ? 1.7 : 1.4), step = [40, 60, 80, 90, 100, 110, 120, 150, 180];
  for (var k = 0; k < step.length; k++) if (step[k] >= at) return { hz: step[k], from: r[0], cond: c };
  return { hz: 200, from: r[0], cond: c };
}

/* ---- layouts ---- ear = ear level channels, h = height, w = .1 bass channel (not the number of sub sockets) */
var LAYOUTS = [{ id: "2.0", ear: 2, w: 0, h: 0 }, { id: "2.1", ear: 2, w: 1, h: 0 }, { id: "3.1", ear: 3, w: 1, h: 0 }, { id: "5.1", ear: 5, w: 1, h: 0 }, { id: "7.1", ear: 7, w: 1, h: 0 }, { id: "9.1", ear: 9, w: 1, h: 0 }, { id: "5.1.2", ear: 5, w: 1, h: 2 }, { id: "7.1.4", ear: 7, w: 1, h: 4 }];
function layout(id) { return LAYOUTS.filter(function (l) { return l.id === id; })[0] || (/^\d+\.\d+(\.\d+)?$/.test(id) ? parse(id) : undefined); }
function place(room) {                              // room: {sofa:'wall'|'free', sides:'both'|'one'|'none', ceil:'yes'|'no', nb:'yes'|'no'}; anything else = unknown
  return LAYOUTS.map(function (l) {
    var why = [], lv = "ok";
    function add(c, x) { why.push(c); if (ORDER[x] > ORDER[lv]) lv = x; }
    if (l.w && room.nb === "yes") add("nb_sub", "cond");
    if (l.ear >= 5) {
      if (room.sides === "none") add("no_sides", "no");
      else if (room.sides === "one") add("one_side", "cond");
      else if (room.sides !== "both") add("sides_unk", "unk");
      if (room.sofa === "wall") add("sofa_wall_5", "cond");
    }
    if (l.ear >= 7) { if (room.sofa === "wall") add("sofa_wall_7", "no"); else if (room.sofa !== "free") add("sofa_unk", "unk"); }
    if (l.ear >= 9) add("wides", "cond");
    if (l.h) { if (room.ceil === "no") add("no_ceiling", "cond"); else if (room.ceil !== "yes") add("ceil_unk", "unk"); }
    return { id: l.id, l: l, level: lv, why: why };
  });
}
function avrLayout(a, id) {                         // what the receiver decodes and what it powers
  var l = layout(id), n = l.ear + l.h, amps = val(a, "amps"), proc = val(a, "proc"), pc = proc ? parseInt(proc, 10) : null, pre = val(a, "pre"), out = [];
  if (pc != null && n > pc) return { verdict: "no", findings: [f("lay_proc", "no", { n: n, proc: proc }, src(a, "proc"))] };
  if (amps === 0) out.push(f("lay_proc_only", "need", { n: n }, src(a, "amps")));
  else if (amps == null) out.push(f("lay_amps_unk", "unk", { n: n }));
  else if (n <= amps) out.push(f("lay_ok", "ok", { n: n, amps: amps }, src(a, "amps")));
  else if (pc != null && n <= pc && pre && parseInt(pre, 10) >= n) out.push(f("lay_ext", "need", { n: n, amps: amps, extra: n - amps }, src(a, "pre")));
  else if (pc != null) out.push(f("lay_ext_unk", "unk", { n: n, amps: amps }));
  else out.push(f("lay_over", "no", { n: n, amps: amps }, src(a, "amps")));
  if (pc == null && amps != null && n <= amps && l.h) out.push(f("lay_proc_unk", "cond", {}));
  return { verdict: worst(out), findings: out };
}

/* ---- prices ---- */
function rate(fx, u) { return u === "USD" ? 1 : typeof fx === "number" ? (u === "EUR" ? fx : 0) : fx && fx[u] > 0 ? fx[u] : 0; }   // units of u for one dollar
var MONEY = { USD: ["price", "price_eu", "price_uk"], EUR: ["price_eu", "price_uk", "price"], GBP: ["price_uk", "price_eu", "price"] };
function price(p, cur, own, fx, c) {                // {v, kind}: 'local' typed by the visitor, 'home' a shop in the visitor's country, 'shop' same currency elsewhere, 'est' converted, 'none'
  if (own && own[p.id] > 0) return { v: own[p.id], kind: "local" };
  var pair = p.type === "speaker" || p.type === "active", ref = null, g = grid(c), k = (MONEY[cur] || MONEY.USD).filter(function (z) { return p.f[z]; });
  if (g) {                                          // the buyer's country first; for anything with a mains plug, a market with the same voltage before one without
    var plug = PLUGGED[p.type] && val(p, "mains") !== "uni", rank = function (z) { var x = p.f[z], l = lowMarket(x.m); return home(x.m, c) ? 0 : (plug && l !== null && !g.mixed && l !== g.low ? 4 : 1) + (x.u === cur ? 0 : 1); };
    k = k.map(function (z, n) { return [rank(z), n, z]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (z) { return z[2]; });
  }
  for (var n = 0; n < k.length; n++) {
    var x = p.f[k[n]], unit = 1;
    if (pair) { if (x.c === "each") unit = needs(p); else if (x.c !== "pair") { ref = ref || x; continue; } }
    var est = x.u !== cur, a = rate(fx, cur), b = rate(fx, x.u); if (est && !(a > 0 && b > 0)) continue;
    return { v: x.v * unit * (est ? a / b : 1), kind: est ? "est" : home(x.m, c) ? "home" : "shop", m: x.m, d: (p.src[x.s || 0] || p.src[0]).d, was: x.u, launch: /launch/.test(x.m), unit: x.c };
  }
  return ref ? { v: null, kind: "none", why: "unit", ref: ref.v, u: ref.u } : { v: null, kind: "none" };
}
function needs(p) { return p.role === "center" || p.one ? 1 : 2; }
function total(parts, cur, own, fx, c) {
  var t = 0, miss = [], est = false;
  parts.forEach(function (p) { var x = price(p, cur, own, fx, c); if (x.v == null) miss.push(p); else { t += x.v; if (x.kind === "est") est = true; } });
  return { v: t, miss: miss, est: est };
}

/* ---- build: every possible system gets the same components, a priority only changes their weights ----
   Hard limits first (mains, sockets, load, budget, locks, filters): what fails there gets no score at all.
   Components are 0..1 or null. null = no data: the weight is shared by the others and the gap is shown as uncertainty, never as a bad mark.
   Price counts once, in "value", and only downwards: nothing here rewards a higher price, a famous name or a commission. */
var GOALS = ["speech", "movies", "music", "both", "simple"];
var COMPS = ["need", "tech", "room", "value", "taste", "reviews", "grow", "easy"];
/* 31.12.2026 (Ash): the technical match leads, price is a tie-breaker. Balanced = technical match 55, needs 20 (14 + 6 for taste), room 15, price 10. What fails technically has no score at all, so no weight and no price can bring it back. */
var TRACKS = {
  balanced: { need: 14, tech: 55, room: 15, value: 10, taste: 6, reviews: 0, grow: 0, easy: 0 },
  value: { need: 15, tech: 45, room: 11, value: 25, taste: 4, reviews: 0, grow: 0, easy: 0 },
  sound: { need: 10, tech: 65, room: 14, value: 3, taste: 8, reviews: 0, grow: 0, easy: 0 },
  cinema: { need: 28, tech: 45, room: 16, value: 7, taste: 4, reviews: 0, grow: 0, easy: 0 },
  future: { need: 14, tech: 45, room: 10, value: 6, taste: 3, reviews: 0, grow: 22, easy: 0 },
  simple: { need: 15, tech: 35, room: 10, value: 7, taste: 3, reviews: 0, grow: 0, easy: 30 },
  personal: { need: 12, tech: 42, room: 12, value: 7, taste: 27, reviews: 0, grow: 0, easy: 0 }
};
function weights(q) {                               // sliders win; otherwise the first priority, or 70/30 with a second one
  var o = {}, a = TRACKS[q.prio] || TRACKS.balanced, b = TRACKS[q.prio2]; if (q.wt) { COMPS.forEach(function (k) { o[k] = Math.max(0, +q.wt[k] || 0); }); if (COMPS.some(function (k) { return o[k] > 0; })) return o; }
  COMPS.forEach(function (k) { o[k] = b && b !== a ? a[k] * .7 + b[k] * .3 : a[k]; }); return o;
}
function shares(comp, w) { var o = Object.assign({}, w); if (comp.taste == null && comp.need != null && w.need) { o.need += o.taste || 0; o.taste = 0; } return o; }      // no taste given: its share belongs to the needs
function mix(comp, w0) { var s = 0, t = 0, w = shares(comp, w0); COMPS.forEach(function (k) { if (comp[k] != null && w[k]) { s += comp[k] * w[k]; t += w[k]; } }); return t ? s / t * 100 : 0; }
function usable(c) { return c.items.filter(function (p) { return p.status !== "quarantine"; }); }
function clamp(x) { return Math.max(0, Math.min(1, x)); }
function mean(list) { var s = 0, t = 0; list.forEach(function (x) { if (x[0] != null) { s += x[0] * x[1]; t += x[1]; } }); return t ? s / t : null; }
var CAL = { "Audyssey MultEQ XT32": 1, "Dirac Live": 1, "ARC Genesis": 1, RoomPerfect: 1, "Trinnov Optimizer": 1, "Audyssey MultEQ XT": .8, "Audyssey MultEQ": .6, YPAO: .6, MCACC: .6 };
function calRank(p) { var e = val(p, "eq"); return e ? Math.max.apply(null, e.map(function (x) { return CAL[x] || 0; }).concat(0)) : null; }
function lowest(p) { var a = val(p, "fr"), b = val(p, "f6"), c = val(p, "f3"); return a ? a[0] : Array.isArray(b) ? b[0] : b || (Array.isArray(c) ? c[0] : c) || null; }
/* What a system can do, in figures a person can check. */
function metrics(x) {
  var P = x.parts, b = P[0], sub = P.filter(function (p) { return p.type === "sub"; })[0], sp = P.filter(function (p) { return p.type === "speaker" && p.role !== "center" && p.role !== "height"; })[0] || (b.type === "active" ? b : null), cen = P.some(function (p) { return p.role === "center"; }), ch = parseInt(val(b, "channels"), 10) || 0;
  var m = { kind: x.kind, sub: !!sub || !!val(b, "sub"), voice: b.type === "soundbar" ? (ch ? ch >= 3 : null) : cen, ears: x.layout ? parseInt(x.layout, 10) || 2 : 2, boxes: 0, plugs: 0, grow: growth(x) };
  if (b.type === "soundbar" && !ch) m.ears = null;
  P.forEach(function (p) { m.boxes += p.type === "speaker" || p.type === "active" ? needs(p) : 1; if (PLUGGED[p.type]) m.plugs++; }); if (b.type === "soundbar" && val(b, "sub")) m.boxes++;
  m.lowp = sub || sp || null; m.low = m.lowp ? lowest(m.lowp) : null; m.fair = m.lowp ? lowFair(m.lowp) : null; m.subs = P.filter(function (p) { return p.type === "sub"; }).length || (m.sub ? 1 : 0); m.heights = P.filter(function (p) { return p.type === "speaker" && p.role === "height"; }).length * 2; var rr = val(b, "rear"); if (b.type === "soundbar" && x.noside && (rr || m.ears >= 5)) { m.ears = 3; m.cut = true; }
  m.match = x.fit ? x.fit.score / 100 : b.type === "active" ? known(b, "spl") ? .85 : .7 : b.type === "soundbar" ? .55 : null;      // amplifier inside the box: matched by the maker, but its loudness is rarely published
  m.head = x.level ? (x.level.lo + x.level.hi) / 2 - (NEED[x.loud] || NEED.mid) : null;
  m.cal = calRank(b);
  var dsp = sub && val(sub, "dsp") || ""; m.adj = m.cal > 0 || /EQ|room correction/.test(dsp);
  var w = sub || sp, bx = w && val(w, "box"), fix = Math.max(m.cal || 0, /automatic|EQ/.test(dsp) ? .8 : 0); m.tight = bx === "sealed" ? 1 : fix >= .8 ? .9 : bx ? .4 : fix ? .6 : null;
  var d = sp && val(sp, "dim"); m.vol = d ? Math.round(d[0] * d[1] * d[2] / 1e6) : null; m.big = sp && sp.role === "tower" ? 2 : sp ? 1 : 0;
  if (m.subs > 1 && m.head != null) m.head += 0;      // two subs help the bass, not the figure for the main speakers
  return m;
}
var FITS = { speech: { bar: .7, act: .45, st: .3, th: .7 }, movies: { bar: .5, act: .3, st: .3, th: .8 }, music: { bar: .1, act: .75, st: .95, th: .35 }, both: { bar: .35, act: .7, st: .7, th: .8 }, simple: { bar: 1, act: .8, st: .35, th: .1 } };
function needScore(x, m, q, g) {
  var b = x.parts[0], s = FITS[g][x.kind], tv = q.use !== "music" && g !== "music";
  if (tv && !(has(b, "inputs", "arc") || has(b, "inputs", "earc") || has(b, "inputs", "optical"))) s -= x.kind === "bar" ? .05 : full(b, "inputs") || !known(b, "inputs") ? .3 : .22;      // no digital socket seen: a confirmed one still comes first
  if (g === "speech" && m.voice) s += .25; if (g === "movies" || g === "both") { if (m.sub && q.nb !== "yes") s += .08; if (m.ears >= 5) s += q.sides === "both" ? .12 : .02; else if (x.kind === "th" && q.sides === "both") s -= .12; if (x.kind === "bar" && m.ears >= 5) s += q.sides === "both" ? .08 : 0; if (m.heights && q.ceil === "yes") s += .05; if (q.seats === "many" && m.voice) s += .04; }
  if (x.kind === "th" && !m.voice) s -= g === "music" ? 0 : .2; return clamp(s);
}
function techScore(m) {
  return mean([[m.match == null ? .45 : m.match, .6], [m.low == null ? .45 : clamp(1 - Math.log(m.fair / 20) / Math.log(4)), .2], [m.kind === "bar" ? .35 : m.kind === "act" ? .8 : 1, .1], [m.cal == null ? .45 : m.cal, .1]]);   // 20 Hz = 1, 80 Hz = 0. An unpublished loudness, bass or calibration figure counts as middling: leaving it out would make the least documented product win
}
function roomScore(x, m, q) {
  if (!["open", "size", "sides", "sofa", "nb", "soft"].some(function (k) { return q[k]; })) return null;
  var s = .8, big = q.open === "yes" || q.size === "l" || q.dist > 4, sub = x.parts.filter(function (p) { return p.type === "sub"; })[0];
  if (big) { if (sub && subFit(sub, q)) s -= .25; else if (sub) s += m.subs > 1 ? .2 : .15; if (m.big === 2) s += .15; else if (!m.sub && m.big === 1) s -= .1; if (x.kind === "bar" && !m.sub) s -= .1; }
  if (q.size === "s") { if (m.big === 2) s -= .3; if (sub && val(sub, "drv") >= 12) s -= .15; if (m.big < 2) s += .1; }
  if (q.nb === "yes") { if (m.sub) s -= .5; if (m.low && m.low < 35) s -= .15; }
  if (q.sides === "none" && m.big === 2) s -= .25; if (q.sofa === "wall" && x.kind === "th" && m.ears >= 5) s -= .08;
  return clamp(s);
}
function valueScore(t, q, x) {                      // only the money: 60% against the budget (full marks up to half of it, .45 at the limit), 40% in absolute terms. A 10% difference moves the total by about two points at most
  var g = clamp(1 - Math.log(Math.max(t / (rate(q.fx, q.cur) || 1), 150) / 150) / Math.log(64)), v = q.budget ? .6 * clamp(1 - Math.max(0, t / q.budget - .5) / .5 * .55) + .4 * g : g;
  if (x && x.parts.length > 1) { var c = function (p) { var z = owns(q, p) ? null : pz(q, p).v; return z || 0; }, s = 0; x.parts.slice(1).forEach(function (p) { if (p.type === "speaker") s += c(p); }); if (s && c(x.parts[0]) > 2 * s) v -= .6; }      // rule of thumb: speakers and room decide more than the amplifier
  return clamp(v);
}
/* Taste. Only wishes that a stored fact can answer. No maker publishes "warm" or "bright" as a figure, so those lead to gear whose tone can be adjusted, not to a brand. */
function tasteScore(x, m, q) {
  var l = [], has1 = function (k, v) { return (q[k] || []).indexOf(v) > -1; }, bass = m.low == null ? null : clamp(1 - Math.log(m.fair / 20) / Math.log(4)), head = m.head == null ? null : clamp(.5 + m.head / 12), adj = m.adj ? 1 : null;
  if (q.tone === "power") l.push([head, 1], [bass, 1]); if (q.tone === "warm" || q.tone === "bright") l.push([adj, 1]);
  if (has1("love", "deep")) l.push([bass, 1]); if (has1("love", "tight") || has1("hate", "boom")) l.push([m.tight, 1]); if (has1("love", "live")) l.push([head, 1]);
  if (has1("love", "stage")) l.push([m.kind === "bar" ? .2 : m.kind === "act" ? .8 : 1, 1]); if (has1("hate", "speech")) l.push([m.voice == null ? null : m.voice ? 1 : .3, 1.5]);
  if (has1("hate", "harsh") || has1("hate", "tiring")) l.push([adj, .7], [head, .7]);
  if (q.brands && q.brands.length) l.push([x.parts.some(function (p) { return q.brands.indexOf(p.brand) > -1; }) ? 1 : 0, 2]);
  return l.length ? mean(l) : null;
}
function tasteUsed(q) {                             // which wishes moved the order, and which we could not use
  var y = [], n = []; if (q.tone === "power") y.push("power"); if (q.tone === "warm" || q.tone === "bright") n.push(q.tone); (q.love || []).forEach(function (k) { (k === "deep" || k === "tight" || k === "live" || k === "stage" ? y : n).push(k); }); (q.hate || []).forEach(function (k) { (k === "nodetail" ? n : y).push(k); }); return { yes: y, no: n };
}
function needOf(x, m, q) { var g = FITS[q.goal] ? q.goal : "both", n = needScore(x, m, q, g), film = q.prio === "cinema" ? .6 : q.prio2 === "cinema" ? .3 : 0; return film ? n * (1 - film) + needScore(x, m, q, "movies") * film : n; }
function comps(x, q) {
  var m = x.m = metrics(x);
  return { need: needOf(x, m, q), tech: techScore(m), room: roomScore(x, m, q), value: valueScore(x.total, q, x), taste: tasteScore(x, m, q), reviews: null, grow: clamp(m.grow / 3), easy: clamp(1.1 - m.boxes * .1 - m.plugs * .08 - (x.kind === "th" ? .1 : 0)) };   // reviews: no source lets us use owners' words or scores, so its weight goes to the others
}
function lockOf(q) { var l = (q.lock || []).slice(); if (q.must && l.indexOf(q.must) < 0) l.push(q.must); return l.filter(Boolean); }
function pz(q, p) { if (!q.memo) return price(p, q.cur, q.own, q.fx, q.country); return q.memo[p.id] || (q.memo[p.id] = price(p, q.cur, q.own, q.fx, q.country)); }
function mz(q, p) { if (!q.mm) return mains(p, q.country); if (!(p.id in q.mm)) q.mm[p.id] = mains(p, q.country); return q.mm[p.id]; }
function owns(q, p) { return (q.have || []).indexOf(p.id) > -1; }
function film(q) { return q.goal !== "music" && q.use !== "music"; }
function dz(q, a, s, n) { var k = a.id + "|" + s.id + "|" + n; if (!q.dm || !a.id || !s.id) return drive(a, s, q.dist, q.loud, q, n); return q.dm[k] || (q.dm[k] = drive(a, s, q.dist, q.loud, q, n)); }
function groupsOf(x, q) {                           // every group of speakers on its own, then the box with all of them at once
  var b = x.parts[0], seen = [], g = [], n = 0; x.parts.forEach(function (p) { if (p.type !== "speaker") return; var k = p.role === "center" ? 1 : 2; n += k; if (seen.indexOf(p) > -1) return; seen.push(p); g.push({ p: p, d: dz(q, b, p, k) }); });
  var ds = g.map(function (z) { return z.d; }), front = ds[0].fit.score, low = Math.min.apply(null, ds.map(function (z) { return z.fit.score; })), mc = b.type === "avr" ? multi(b, n, ds) : null, bad = g.filter(function (z) { return z.d.fit.block; });
  g.slice(1).forEach(function (z) { x.notes = x.notes.concat(z.d.findings.filter(function (y) { return y.level !== "ok"; }).map(function (y) { return Object.assign({ of: z.p }, y); })); }); if (mc) x.notes = x.notes.concat(mc);
  x.drive = worst(ds.map(function (z) { return { level: z.verdict }; })); x.fit = { score: (.6 * front + .4 * low) * (mc ? { mc_ok: 1, mc_half: .95, mc_load: .9, mc_unk: .85 }[mc.code] : 1), block: bad.length > 0, fail: bad.some(function (z) { return z.d.fit.fail; }), short: ds.some(function (z) { return z.fit.short; }), codes: [].concat.apply([], ds.map(function (z) { return z.fit.codes; })), why: [].concat.apply(mc && mc.code !== "mc_ok" ? ["cf_multi"] : [], ds.map(function (z) { return z.fit.why; })) };
}
/* Turns a list of parts into a system: used for candidates, for a shared link and for a saved system. */
function assemble(parts, q, kind, lay, d) {
  var x = { parts: parts, noside: q.sides === "none" || q.sides === "one", notes: [], est: false, total: 0, miss: [], loud: q.loud || "mid" }, b = parts[0], sp = parts.filter(function (p) { return p.type === "speaker" && p.role !== "center" && p.role !== "height"; }), hi = parts.filter(function (p) { return p.role === "height"; }).length * 2, sub = parts.filter(function (p) { return p.type === "sub"; }), c = parts.some(function (p) { return p.role === "center"; });
  x.kind = kind || { avr: "th", amp: "st", active: "act", soundbar: "bar" }[b.type] || "st"; x.layout = lay || (b.type === "soundbar" ? val(b, "channels") || "" : (sp.length > 1 ? c ? 5 : 4 : c ? 3 : 2) + "." + sub.length + (hi ? "." + hi : ""));
  parts.forEach(function (p) { if (owns(q, p)) return; var z = pz(q, p); if (z.v == null) x.miss.push(p); else { x.total += z.v; if (z.kind === "est") x.est = true; } });
  if (b.type === "amp" || b.type === "avr") { if (sp[0]) { d = dz(q, b, sp[0], 2); x.notes = d.findings; x.level = d.level; x.drive = d.verdict; groupsOf(x, q); } if (b.type === "amp" && sub[0]) { var s2 = subTo(b, sub[0]); x.notes = x.notes.concat(s2.findings); } } else if (b.type === "active") { x.notes = ["act_sub_later"]; if (lowest(b) == null && !known(b, "spl")) x.drive = "unk"; if (sub[0]) x.notes = x.notes.concat(subTo(b, sub[0]).findings); }
  if (b.type === "soundbar" && film(q)) { var rs = val(b, "rear"), many = parseInt(val(b, "channels"), 10) >= 5; if (rs) x.notes = x.notes.concat(x.noside ? f("bar_rear_no", "cond", {}, src(b, "rear")) : q.sides === "both" ? f("bar_rear_ok", "ok", {}, src(b, "rear")) : f("bar_rear_ask", "cond", {}, src(b, "rear"))); else if (many && q.sides !== "both") x.notes = x.notes.concat(f("bar_many", "cond", { ch: val(b, "channels") }, src(b, "channels"))); }
  sub.forEach(function (p, i) { if (sub.indexOf(p) !== i) return; var z = subFit(p, q); if (z) x.notes = x.notes.concat(z); });
  if (x.kind === "th") { if (sp.length > 1 && q.sides !== "both") x.notes = x.notes.concat(f(q.sides === "none" ? "th_sides_no" : q.sides === "one" ? "th_sides_one" : "th_sides_ask", "cond", {})); if (hi && q.ceil !== "yes") x.notes = x.notes.concat(f(q.ceil === "no" ? "th_ceil_no" : "th_ceil_ask", "cond", {})); }
  var got = {}; x.notes = x.notes.filter(function (z) { if (!z.code) return true; var k = z.code + (z.of ? z.of.id : "") + JSON.stringify(z.data); return got[k] ? false : got[k] = true; });
  x.mains = parts.map(function (p) { return mz(q, p); }).filter(Boolean); return x;
}
/* Drops what at least five others beat or equal on every known point for no more money. Unknown points are never held against a product. */
function thin(list, cost, keys, keep) {
  if (list.length < 40) return list; var v = list.map(function (p) { return [cost(p), keys(p)]; });
  return list.filter(function (p, i) { if (keep(p)) return true; var n = 0; for (var j = 0; j < list.length && n < 5; j++) { if (j === i || v[j][0] > v[i][0]) continue; var a = v[j][1], b = v[i][1], ok = a[0] === b[0], more = v[j][0] < v[i][0]; for (var k = 1; ok && k < a.length; k++) { if (a[k] == null || b[k] == null) ok = false; else if (a[k] < b[k]) ok = false; else if (a[k] > b[k]) more = true; } if (ok && (more || j < i)) n++; } return n < 5; });
}
function pool(c, q) {                               // every system that passes the hard limits, scored
  q = Object.assign({}, q, { memo: {}, mm: {}, dm: q.dm || {} });
  var all = usable(c), locks = lockOf(q), cand = [], w = weights(q), ban = q.ban || [], byT = {}, P = {}, music = q.goal === "music" || q.use === "music", cap = q.budget || Infinity;
  function locked(p) { return locks.indexOf(p) > -1; }
  function cost(p) { if (!(p.id in P)) { var x = owns(q, p) ? { v: 0 } : price(p, q.cur, q.own, q.fx, q.country); P[p.id] = x.v == null ? null : x.v; } return P[p.id]; }
  function role(p) { return p.type !== "speaker" ? p.type : p.role === "center" ? "center" : p.role === "surround" ? "surround" : "speaker"; }
  locks.forEach(function (p) { (byT[role(p)] = byT[role(p)] || []).push(p); });
  function list(t, r) {
    if (byT[t]) return byT[t];
    return all.filter(function (p) { return p.type === (t === "center" || t === "surround" ? "speaker" : t) && (!p.old || owns(q, p)) && !p.kind && (!r || r.indexOf(p.role) > -1) && cost(p) != null && cost(p) <= cap && !(p.type === "sub" && known(p, "inputs") && val(p, "inputs").join() === "net") && ban.indexOf(p.brand) < 0 && (q.skip || []).indexOf(p.id) < 0 && plugOk(p, q.country); });
  }
  function box(p) { return locked(p) || (q.conn || []).every(function (k) { return k === "arc" ? has(p, "inputs", "arc") || has(p, "inputs", "earc") : k === "digital" ? has(p, "inputs", "optical") || has(p, "inputs", "coax") || has(p, "inputs", "usb") : has(p, "inputs", k); }) && (!q.calib || (val(p, "eq") || []).some(function (e) { return q.calib === "any" ? CAL[e] : e.indexOf(q.calib) === 0; })); }
  function spk(p) { return locked(p) || (!q.form || p.role === q.form) && (!q.cab || val(p, "box") === q.cab); }
  function can() { var t = 0; for (var i = 0; i < arguments.length; i++) { var y = cost(arguments[i]); if (y == null) return false; t += y; } return t <= cap; }
  function push(kind, parts, lay, d) {
    for (var i = 0; i < locks.length; i++) if (parts.indexOf(locks[i]) < 0) return null;
    var x = assemble(parts, q, kind, lay, d); if (x.miss.length || x.total > cap + .5) return null; if (x.mains.some(function (z) { return z.level === "no"; }) && !locks.length) return null; if (x.fit && x.fit.block && !forced(x)) return null;
    x.comp = comps(x, q); x.score = mix(x.comp, w) - risk(x); if (q.nb === "yes" && !locks.length && x.kind !== "bar" && x.m.sub) return null; cand.push(x); return x;
  }
  function forced(x) { return locked(x.parts[0]) && x.parts.some(function (p) { return p.type === "speaker" && locked(p) && dz(q, x.parts[0], p, p.role === "center" ? 1 : 2).fit.block; }); }      // both were fixed by the visitor: shown, with the mismatch said and a way out next to it
  function hopeless(a, s) { return dz(q, a, s, 2).fit.block && !(locked(a) && locked(s)); }
  var only = Object.keys(byT), sep = !q.kind || q.kind !== "one";
  if (only.every(function (t) { return t === "soundbar"; }) && !q.form && !q.cab) list("soundbar").filter(box).forEach(function (b) { push("bar", [b]); });
  if (only.every(function (t) { return t === "active" || t === "sub"; }) && !q.form) list("active").filter(box).filter(spk).forEach(function (a) { if (!music && !locked(a) && !(has(a, "inputs", "arc") || has(a, "inputs", "earc") || has(a, "inputs", "optical")) && q.goal === "simple") return; push("act", byT.sub ? [a].concat(byT.sub) : [a], byT.sub ? "2.1" : "2.0"); });
  if (!sep || byT.soundbar || byT.active) return cand;
  var spks = list("speaker", ["bookshelf", "tower"]).filter(spk), cens = list("center", ["center"]), subs = list("sub"), surr = list("surround", ["surround"]), cl = {}; cens.forEach(function (x) { var k = x.brand + "|" + line(x); if (!cl[k] || cost(x) < cost(cl[k])) cl[k] = x; });
  function cenOf(s) { return byT.center ? byT.center[0] : cl[s.brand + "|" + line(s)]; }
  function sens(p) { var z = sensRange(p); return z ? z.lo : null; }
  spks = thin(spks, cost, function (p) { var l = lowest(p), z = val(p, "znom"); return [p.role + !!cenOf(p) + (q.brands || []).indexOf(p.brand) + (val(p, "box") || ""), l == null ? null : -l, sens(p), z || null]; }, locked);
  var front = [], lo = 1e9; subs.slice().sort(function (a, b) { return cost(a) - cost(b); }).forEach(function (s) { var l = lowest(s); if (byT.sub || l != null && l < lo - .5 && !(cost(s) > 2500 && front.length > 6)) { front.push(s); if (l != null) lo = l; } });
  function subsFor(rest, brand) {
    if (byT.sub) return byT.sub.length > 1 ? [byT.sub] : byT.sub.map(function (s) { return [s]; }); var f = front.filter(function (s) { return cost(s) <= rest; }), o = [f[0], f[f.length >> 1], f[f.length - 1]], b = subs.filter(function (s) { return s.brand === brand && cost(s) <= rest; }).sort(function (x, y) { return cost(x) - cost(y); }).slice(0, 2);
    return o.concat(b).filter(function (s, i, a) { return s && a.indexOf(s) === i; }).map(function (s) { return [s]; });
  }
  if (!byT.avr && !byT.center && !byT.surround) {
    var amps = thin(list("amp").filter(box), cost, function (a) { var p = ampPower(a), i = val(a, "inputs"); return [(i || []).filter(function (k) { return /arc|optical|phono|net|usb/.test(k); }).sort().join() + has(a, "outputs", "sub") + has(a, "outputs", "pre") + (calRank(a) || 0) + (q.brands || []).indexOf(a.brand), p ? p.w : null, val(a, "w4") || 0]; }, locked), st = [];
    amps.forEach(function (a) { spks.forEach(function (s) { if (!can(a, s) || hopeless(a, s)) return; var x = push("st", [a, s], "2.0"); if (x) st.push(x); else if (byT.sub) st.push({ parts: [a, s], score: 0 }); }); });
    if (q.nb !== "yes" || byT.sub) { st.sort(function (a, b) { return b.score - a.score; }); var seen = {}, k = 0; for (var n = 0; n < st.length && k < (byT.sub ? 400 : 110); n++) { var a = st[n].parts[0], s = st[n].parts[1]; if (!byT.sub && ((seen[a.id] = (seen[a.id] || 0) + 1) > 10 || (seen[s.id] = (seen[s.id] || 0) + 1) > 8)) continue; k++; subsFor(cap - cost(a) - cost(s), s.brand).forEach(function (u) { if (byT.sub || /ok|cond/.test(subTo(a, u[0]).verdict)) push("st", [a, s].concat(u), "2.1"); }); } }
  }
  if (!byT.amp) list("avr").filter(box).forEach(function (a) {
    if (!ampPower(a) && !locked(a)) return; var five = (!q.sides || q.sides === "both" || !!byT.surround) && avrLayout(a, "5.1").verdict === "ok";
    spks.forEach(function (s) {
      if (!can(a, s) || hopeless(a, s)) return; var ce = cenOf(s), d = null; if (ce && dz(q, a, ce, 1).fit.block && !byT.center) ce = null;
      if (!ce) { if (byT.speaker || music || q.form || q.cab) { push("th", [a, s], "2.0", d); subsFor(cap - cost(a) - cost(s), s.brand).slice(0, 3).forEach(function (u) { if (q.nb !== "yes" || byT.sub) push("th", [a, s].concat(u), "2.1", d); }); } return; }
      if (!can(a, s, ce)) return; var base = [a, s, ce], rest = cap - cost(a) - cost(s) - cost(ce), su = byT.surround ? byT.surround[0] : s.role === "bookshelf" ? s : spks.filter(function (x) { return x.brand === s.brand && x.role === "bookshelf" && line(x) === line(s); })[0] || surr.filter(function (x) { return x.brand === s.brand; })[0], ss = q.nb === "yes" && !byT.sub ? [] : subsFor(rest, s.brand);
      push("th", base, "3.0", d); ss.forEach(function (u) { push("th", base.concat(u), "3.1", d); });
      if (five && su && can(a, s, ce, su)) { if (su === s || cost(su) != null) { push("th", base.concat(su), "5.0", d); subsFor(rest - cost(su), s.brand).forEach(function (u) { if (q.nb !== "yes" || byT.sub) push("th", base.concat(su, u), "5.1", d); }); } }
    });
  });
  if (film(q) && q.goal !== "simple" && !byT.surround) {                      // heights and a second identical sub: only on top of a 5.1 that already does well, only where there is a place, a channel and an output
    var deep5 = cand.filter(function (x) { return x.kind === "th" && x.m.ears >= 5; }).sort(function (a, b) { return b.score - a.score; }), sn = {}, hs = q.ceil === "yes" ? all.filter(function (p) { return p.role === "height" && !p.old && cost(p) != null; }) : [], big = (q.open === "yes" || q.size === "l") && q.loud !== "low" || q.loud === "high" && q.size !== "s";
    deep5.filter(function (x) { var k = x.parts[0].id + x.parts[1].brand; sn[k] = (sn[k] || 0) + 1; return sn[k] <= 2; }).slice(0, 40).forEach(function (x) {
      var a = x.parts[0], s = x.parts.filter(function (p) { return p.type === "sub"; })[0], tw = big && s && val(a, "subs") >= 2 && q.nb !== "yes" ? [s] : null; if (tw) push("th", x.parts.concat(tw), "5.2", { verdict: x.drive, findings: x.notes.filter(function (z) { return z.code !== "sub_small"; }), level: x.level });
      (hs.some(function (h) { return h.brand === x.parts[1].brand || locked(h); }) ? hs.filter(function (h) { return h.brand === x.parts[1].brand || locked(h); }) : hs.slice().sort(function (u, v) { return cost(u) - cost(v); })).slice(0, 2).forEach(function (h) { [2, 4].forEach(function (n) { if (avrLayout(a, "5.1." + n).verdict !== "ok") return; var pp = x.parts.concat(n === 4 ? [h, h] : [h]); push("th", pp, null, { verdict: x.drive, findings: x.notes, level: x.level }); if (tw) push("th", pp.concat(tw), null, { verdict: x.drive, findings: x.notes, level: x.level }); }); });
    });
  }
  return cand;
}
function risk(x) { return x.mains.some(function (z) { return z.level === "unk"; }) ? 4 : 0; }      // same fit: the one whose voltage we can place comes first
function rank(a, b) { return b.score - a.score || a.total - b.total || (ids(a) < ids(b) ? -1 : 1); }
function finish(x, q) {                             // everything the screen needs to explain one system
  var fd = x.notes.concat(x.mains); fd.fit = x.fit ? x.fit.why : []; x.conf = confidence(x.parts, fd, q); x.next = future(x, q || {}); x.tips = roomTips(q, x.parts); if (!x.comp) x.comp = comps(x, q); if (x.score == null) x.score = mix(x.comp, weights(q)) - risk(x);
  x.unknown = x.parts.filter(function (p, n) { return x.parts.indexOf(p) === n; }).map(function (p) { return { p: p, k: unknowns(p) }; }).filter(function (z) { return z.k.length; }); return x;
}
function evaluate(c, q, list) { var parts = list.map(function (i) { return typeof i === "string" ? c.items.filter(function (p) { return p.id === i; })[0] : i; }).filter(Boolean), r = { soundbar: 0, active: 0, avr: 0, amp: 0, speaker: 1, sub: 3 }; if (!parts.length) return null; parts = parts.map(function (p, i) { return [p.role === "center" ? 1.5 : r[p.type] == null ? 4 : r[p.type], i, p]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (z) { return z[2]; }); if (!/^(soundbar|active|avr|amp)$/.test(parts[0].type)) return null; if (parts.length < 2 && /^(avr|amp)$/.test(parts[0].type)) return null; return finish(assemble(parts, q), q); }
function reasons(x, set, w) {                       // the two components that lift it most above the other systems that also fit
  var o = COMPS.filter(function (k) { return x.comp[k] != null && w[k]; }).map(function (k) { var s = 0, n = 0; set.forEach(function (y) { if (y.comp[k] != null) { s += y.comp[k]; n++; } }); return [k, (x.comp[k] - (n ? s / n : 0)) * w[k]]; }).sort(function (a, b) { return b[1] - a[1]; }); return o.filter(function (z) { return z[1] > .4; }).slice(0, 2).map(function (z) { return z[0]; });
}
function bare(x, w) { return mix(x.comp, Object.assign({}, w, { value: 0 })) - risk(x); }      // the match without the price part: is a little more money worth showing at all?
function good(set) { var g = set.filter(function (x) { return x.comp.need >= .4 && x.drive !== "unk"; }), h = g.filter(function (x) { return !(x.fit && x.fit.short); }); return h.length ? h : g.length ? g : set.filter(function (x) { return x.comp.need >= .4; }); }
/* The same candidates judged again as if the place at the sides were known: the card then shows the very system, price and reasons the next screen shows. */
function answered(set, q, sides, w, locks) {
  var z = Object.assign({}, q, { sides: sides, memo: {}, mm: {}, dm: q.dm || {} }), g = [], raw = [];
  function light(x) { var c = Object.assign({}, x.comp, { need: needOf(x, x.kind === "bar" ? metrics(Object.assign({}, x, { noside: sides === "none" })) : x.m, z), room: roomScore(x, x.m, z) }), y = { src: x, parts: x.parts, total: x.total, kind: x.kind, layout: x.layout, m: x.m, fit: x.fit, drive: x.drive, mains: x.mains, comp: c }; y.score = mix(c, w) - risk(y); return y; }
  set.forEach(function (x) { if (sides === "none" && x.kind === "th" && x.m.ears >= 5) return; raw.push(light(x)); }); g = good(raw); if (!g.length && locks.length) g = raw; if (!g.length) return null;
  var top = function (l) { return l.reduce(function (m, y) { return !m || rank(m, y) > 0 ? y : m; }, null); }, want = function (x) { return x.kind === "th" && (sides === "both" ? x.m.ears >= 5 : x.m.ears < 5); }, m = leader(g.sort(rank), z); if (!m || !want(m)) m = top(g.filter(want)); if (!m) return null;
  var x = m.src, y = assemble(x.parts, z, x.kind, x.layout, { verdict: x.drive, findings: x.notes.filter(function (n) { return n.code && !/^(th_|bar_)/.test(n.code); }), level: x.level }); y.comp = comps(y, z); y.score = mix(y.comp, w) - risk(y); return finish(y, z);
}
function leader(g, q) {                             // the first recommendation
  var main = q.brands && q.brands.length ? g.filter(function (x) { return x.parts.some(function (p) { return q.brands.indexOf(p.brand) > -1; }); })[0] || g[0] : g[0]; if (!main) return null;
  if ((q.have || []).length) { var held = function (x) { return x.parts.filter(function (p) { return owns(q, p); }).length; }, hb = g.reduce(function (m, x) { return !m || held(x) > held(m) ? x : m; }, null); if (hb && held(hb) > held(main) && main.total > hb.total + 1 && !proven(diff(hb, main))) main = hb; }      // money only for a gain that can be shown
  if (!(q.brands || []).length && main.fit && !main.fit.block && !owns(q, main.parts[0])) { var CR = { high: 2, mid: 1, low: 0 }, lv = function (x) { return CR[sure(x.fit.why).level]; }, top = main, mine = lockOf(q).some(function (p) { return p.type === "speaker"; }), gapw = !mine ? 1 : lv(top) ? 3 : 10; main = g.reduce(function (m, x) { return x.fit && x.kind === top.kind && x.layout === top.layout && x.score > top.score - gapw && x.comp.tech >= top.comp.tech - (mine ? .02 : .001) && lv(x) > lv(m) ? x : m; }, top); }      // less than a point apart: the better documented match first. With the speakers fixed, the same rule as matchBox()
  return main;
}
function build(c, q) {                              // q {goal,use,budget,flex,cur,dist,loud,sofa,sides,ceil,nb,open,size,soft,own,fx,country,lock[],have[],prio,prio2,wt,tone,love[],hate[],brands[],ban[],form,cab,conn[],calib}
  var locks = lockOf(q), miss = locks.filter(function (p) { return !owns(q, p) && price(p, q.cur, q.own, q.fx, q.country).v == null; })[0], all = usable(c), w = weights(q); if (miss) return { picks: [], tried: 0, needPrice: miss, cheapest: null, place: place(q) };   // unknown total: never "within budget"
  var room = q.budget && q.flex === "yes", set = pool(c, room ? Object.assign({}, q, { budget: q.budget * 1.15 }) : q), over = null, out = [], p1 = TRACKS[q.prio] ? q.prio : "balanced";
  if (room) { set.forEach(function (x) { x.comp.value = valueScore(x.total, q, x); x.score = mix(x.comp, w) - risk(x); }); over = good(set.filter(function (x) { return x.total > q.budget; })).sort(function (a, b) { return bare(b, w) - bare(a, w) || rank(a, b); })[0]; set = set.filter(function (x) { return x.total <= q.budget; }); }
  var g = good(set); if (!g.length && locks.length) g = set; g.sort(rank); var tried = set.length;
  if (!g.length) return { picks: [], tried: tried, cheapest: cheapest(all, q), place: place(q), why: locks.length || q.budget ? why(c, q) : null, over: over && finish(over, q) };
  var main = leader(g, q); main.pick = q.wt ? "custom" : p1; main.why = reasons(main, g, w); out.push(main);
  if (main.fit && main.fit.block) main.fix = matchBox(c, Object.assign({}, q, { budget: q.budget || 0, lock: [], types: main.parts[0].type }), main.parts.filter(function (p, i, a) { return p.type === "speaker" && a.indexOf(p) === i; }).map(function (p) { return { p: p, n: p.role === "center" ? 1 : 2 }; }), main.parts[0].type === "avr" ? main.layout : "");
  (p1 === "balanced" ? ["value", "future"] : p1 === "value" ? ["balanced", "sound"] : ["balanced", "value"]).forEach(function (r) {
    var t = Object.assign({}, q, { prio: r, prio2: null, wt: null }), tw = weights(t), best = null, s; g.forEach(function (x) { if (r === "value" && x.total > main.total * .8 && x !== main) return; if (r === "future" && x !== main && x.m.grow <= main.m.grow) return; s = mix(x.comp, tw) - risk(x); if (!best || s > best[0] || s === best[0] && x.total < best[1].total) best = [s, x]; });
    if (!best) return; if (out.indexOf(best[1]) > -1) { best[1].also = best[1].also || r; return; } var x = best[1], close = out.some(function (y) { return y.kind === x.kind && y.parts[0] === x.parts[0] && y.parts[1] === x.parts[1]; }); if (close) return; x.pick = r; x.why = reasons(x, g, tw); out.push(x);
  });
  if ((q.have || []).length) out = out.filter(function (x, i) { return !i || x.total <= main.total + 1 || proven(diff(main, x)) && x.score > main.score - 8; });      // what the visitor owns is not replaced for a different number on paper
  if (out.length < 3 && !(q.have || []).length) { var al = g.filter(function (x) { return x.score >= main.score - 25 && out.every(function (y) { return y.kind !== x.kind; }); })[0]; if (al) { al.pick = "other"; al.why = reasons(al, g, w); out.push(al); } }
  out.forEach(function (x) { finish(x, q); }); if (over && bare(over, w) > bare(main, w) + 1.5) { finish(over, q); over.diff = diff(main, over); } else over = null;
  var fork = null; if (!q.sides && film(q) && main.kind === "th") { var f3 = answered(set, q, "none", w, locks), f5 = answered(set, q, "both", w, locks); if (f3 && f5) fork = { a: f3, b: f5, d: diff(f3, f5) }; }
  var next = main.kind === "th" && film(q) && !main.m.heights && main.m.subs < 2 ? q.ceil === "yes" && g.filter(function (x) { return x.kind === "th" && x.parts[0] === main.parts[0] && x.m.heights && x.m.subs < 2; })[0] || q.ceil === "yes" && g.filter(function (x) { return x.kind === "th" && x.m.heights && x.m.subs < 2; })[0] || g.filter(function (x) { return x.kind === "th" && x.parts[0] === main.parts[0] && (x.m.heights || x.m.subs > 1); })[0] || g.filter(function (x) { return x.kind === "th" && (x.m.heights || x.m.subs > 1); })[0] || null : null; if (next) { finish(next, q); next.diff = diff(main, next); }      // a larger layout is shown as a step you may take, never as the answer because the budget allows it
  var tie = ties(out.map(function (x) { return x.score; })); out.forEach(function (x, i) { x.tie = tie[i]; });
  return { step: next, fork: fork, picks: out, tried: tried, cheapest: cheapest(all, q), place: place(q), over: over, w: w, taste: tasteUsed(q), spare: !!q.budget && main.total < q.budget * .6 };
}
/* Nothing fits: which limit is in the way? Tried one at a time, so the answer is something the visitor can change. */
function why(c, q) {
  var o = [], f = { ban: null, form: null, cab: null, conn: null, calib: null, brands: null }, a;
  if (q.budget) { a = pool(c, Object.assign({}, q, { budget: 0 })); if (a.length) o.push(["budget", a.reduce(function (m, x) { return Math.min(m, x.total); }, 1e9)]); }
  if (["form", "cab", "calib"].some(function (k) { return q[k]; }) || (q.ban || []).length || (q.conn || []).length) if (pool(c, Object.assign({}, q, f)).length) o.push(["filters"]);
  if (lockOf(q).length && !o.length) o.push(["lock"]); return o;
}

/* ---- change a system with one press ---- */
var ACTS = ["cheaper", "sound", "bass", "tight", "dialog", "cinema", "warm", "detail", "smaller", "cables", "quiet", "amp", "speakers", "sub", "brand", "plus10", "minus20"];
function acts(x, q) {                               // only what makes sense for this system
  var m = x.m || metrics(x), sep = x.parts.length > 1, film = q.goal !== "music" && q.use !== "music";
  return ACTS.filter(function (a) { return a === "bass" ? q.nb !== "yes" : a === "tight" ? (m.sub || m.low && m.low < 45) && m.tight !== 1 : a === "dialog" ? film && !m.voice : a === "cinema" ? film && !(m.ears >= 5 && m.sub) : a === "smaller" ? m.big === 2 || m.vol > 8 : a === "cables" ? m.boxes > 2 : a === "quiet" ? q.nb !== "yes" && (m.sub || m.low && m.low < 40) : a === "amp" || a === "speakers" ? sep : a === "sub" ? x.parts.some(function (p) { return p.type === "sub"; }) : a === "plus10" || a === "minus20" ? !!q.budget : true; });
}
function diff(a, b) {                               // what is measurably different; nothing about "better sound" unless a figure says so
  var x = a.m || metrics(a), y = b.m || metrics(b), up = [], down = [], unk = []; function put(c, good, d) { (good ? up : down).push({ code: c, data: d || {} }); }
  var bc = x.lowp && y.lowp ? bassCmp(x.lowp, y.lowp) : { r: "none" }, bd = { a: x.low, b: y.low };
  if (bc.r === "lower") put("df_deeper", 1, bd); else if (bc.r === "higher") put("df_lighter", 0, bd); else if (bc.r === "likely_lower") put("df_likely", 1, bd); else if (bc.r === "likely_higher") put("df_unlikely", 0, bd); else if (bc.r === "unclear") unk.push("lowm"); else if (bc.r === "none" && (x.low || y.low)) unk.push("low");
  if (x.head != null && y.head != null) { var h = Math.round(y.head - x.head); if (h >= 2) put("df_louder", 1, { d: h }); else if (h <= -2) put("df_quieter", 0, { d: -h }); } else if (x.head != null || y.head != null) unk.push("head");
  if (x.voice != null && y.voice != null && x.voice !== y.voice) put(y.voice ? "df_voice" : "df_novoice", y.voice); if (x.ears && y.ears && x.ears !== y.ears && (x.ears >= 5 || y.ears >= 5)) put(y.ears > x.ears ? "df_round" : "df_noround", y.ears > x.ears, { a: x.ears, b: y.ears });
  if (x.heights !== y.heights) put(y.heights > x.heights ? "df_height" : "df_noheight", y.heights > x.heights, { n: y.heights || x.heights }); if (x.subs > 0 && y.subs > 0 && x.subs !== y.subs) put(y.subs > x.subs ? "df_moresubs" : "df_fewersubs", y.subs > x.subs); if (x.sub !== y.sub) put(y.sub ? "df_sub" : "df_nosub", y.sub); if ((x.kind === "bar") !== (y.kind === "bar")) put(y.kind === "bar" ? "df_onebox" : "df_wide", y.kind !== "bar");
  if (x.cal != null && y.cal != null && Math.abs(x.cal - y.cal) > .15) put(y.cal > x.cal ? "df_cal" : "df_nocal", y.cal > x.cal); if (x.tight != null && y.tight != null && Math.abs(x.tight - y.tight) > .25) put(y.tight > x.tight ? "df_tight" : "df_loose", y.tight > x.tight);
  if (x.boxes !== y.boxes) put(y.boxes < x.boxes ? "df_fewer" : "df_more", y.boxes < x.boxes, { a: x.boxes, b: y.boxes }); if (x.big !== y.big && x.big && y.big) put(y.big < x.big ? "df_small" : "df_big", y.big < x.big); else if (x.vol && y.vol && Math.abs(x.vol - y.vol) > x.vol * .15) put(y.vol < x.vol ? "df_small" : "df_big", y.vol < x.vol);
  if (Math.abs(x.grow - y.grow) >= .5) put(y.grow > x.grow ? "df_grow" : "df_nogrow", y.grow > x.grow);
  var left = b.parts.slice(), out = []; a.parts.forEach(function (p) { var i = left.indexOf(p); if (i > -1) left.splice(i, 1); else out.push(p); });
  return { lost: losses(a, b), out: out, "in": left, d: b.total - a.total, pct: a.total ? Math.round((b.total - a.total) / a.total * 100) : 0, up: up, down: down, unk: unk, lowc: bc.r === "unclear" ? { a: bc.ca, b: bc.cb } : null };
}
function tweak(c, q, cur, act) {                    // cur: evaluated system. Returns {sys, diff} | {advice} | {fail, why}
  var m = cur.m || metrics(cur), locks = lockOf(q), nq = Object.assign({}, q, { lock: locks, must: null }), cap = q.budget ? Math.max(q.budget, cur.total) : 0, skip = (q.skip || []).slice(), set, test, gain = function () { return 0; };
  function group(p) { return p.type === "sub" ? "sub" : p.type === "speaker" ? "speakers" : "amp"; }
  if (act === "minus20") cap = q.budget * .8; if (act === "plus10") cap = q.budget * 1.1; if (act === "quiet") nq.nb = "yes"; if (cap) nq.budget = cap;
  if (act === "amp" || act === "speakers" || act === "sub") { if (locks.some(function (p) { return group(p) === act; })) return { fail: "locked", why: [["lock"]] }; nq.lock = cur.parts.filter(function (p, i) { return group(p) !== act && cur.parts.indexOf(p) === i; }); cur.parts.forEach(function (p) { if (group(p) === act) skip.push(p.id); }); if (!nq.budget) nq.budget = 0; }
  nq.skip = skip; if (nq.budget) nq.lock.forEach(function (p) { if (price(p, q.cur, q.own, q.fx, q.country).v == null && !owns(q, p)) nq.have = (nq.have || []).concat(p.id); });
  set = good(pool(c, nq)); if (!set.length && nq.lock.length) set = pool(c, nq); var same = ids(cur); set = set.filter(function (x) { return ids(x) !== same; });
  if (act === "cheaper") test = function (x) { return x.total <= cur.total * .9; }; if (act === "minus20") test = function (x) { return x.total <= cap; }; if (act === "plus10") { test = function (x) { return (x.comp.tech >= cur.comp.tech + .02 || x.comp.need > cur.comp.need + .02) && proven(diff(cur, x)); }; gain = function (x) { return (x.comp.tech - cur.comp.tech) * 60; }; }
  if (act === "sound") { test = function (x) { return x.comp.tech >= cur.comp.tech + .03 && x.comp.need >= cur.comp.need - .1 && proven(diff(cur, x)); }; gain = function (x) { return (x.comp.tech - cur.comp.tech) * 80; }; }
  if (act === "bass") { if (m.low && m.low <= 21) return { advice: "bass" }; test = function (x) { if (!m.lowp || !m.low) return x.m.sub && !m.sub; var b = bassCmp(m.lowp, x.m.lowp).r; return b === "lower" || b === "likely_lower"; }; gain = function (x) { return m.low && bassCmp(m.lowp, x.m.lowp).r === "lower" ? 6 : 0; }; }      // below 20 Hz nobody hears a tone: a lower figure is no reason to pay more
  if (act === "tight") { test = function (x) { return x.m.tight != null && x.m.tight > (m.tight == null ? .6 : m.tight + .2) && (!m.low || !x.m.low || x.m.low <= m.low * 1.35); }; gain = function (x) { return x.m.tight * 10; }; }
  if (act === "dialog") test = function (x) { return x.m.voice === true; }; if (act === "cinema") { test = function (x) { return x.m.ears > (m.ears || 2) || x.m.sub && !m.sub; }; gain = function (x) { return (x.m.ears || 2) * 2 + (x.m.sub ? 5 : 0); }; }
  if (act === "warm") test = function (x) { return !m.adj && x.m.adj && x.kind !== "bar"; }; if (act === "detail") test = function (x) { return m.kind === "bar" ? x.kind !== "bar" : m.cal != null && x.m.cal >= .8 && x.m.cal > m.cal + .15; };
  if (act === "smaller") test = function (x) { return x.m.big < m.big || m.vol && x.m.vol && x.m.vol < m.vol * .8; }; if (act === "cables") { test = function (x) { return x.m.boxes < m.boxes; }; gain = function (x) { return (m.boxes - x.m.boxes) * 2; }; } if (act === "quiet") test = function (x) { return !x.m.sub; };
  if (act === "brand") test = function (x) { return x.parts.every(function (p) { return locks.indexOf(p) > -1 || cur.parts.every(function (y) { return y.brand !== p.brand; }); }); }; if (!test) test = function () { return true; };
  var implied = { cables: 1, quiet: 1 }[act], okset = set.filter(test), intact = okset.filter(function (x) { return !losses(cur, x).length; }), trade = false; if (!implied) { if (intact.length) okset = intact; else trade = okset.length > 0; } else if (act === "quiet") { intact = okset.filter(function (x) { return !losses(cur, x).some(function (z) { return z !== "ls_sub"; }); }); if (intact.length) okset = intact; }      // a change of degree never quietly removes the centre, the surrounds or the sub
  if (act !== "plus10" && act !== "sound") { var near = okset.filter(function (x) { return x.total <= Math.max(cur.total * 1.3, cur.total + 150); }); if (near.length) okset = near; }      // a small wish does not double the price when a close one exists
  var w = weights(q), hit = okset.map(function (x) { var k = 0; cur.parts.forEach(function (p) { if (x.parts.indexOf(p) > -1) k++; }); return [mix(x.comp, w) - risk(x) + gain(x) + (act === "brand" ? 0 : 7 * k / cur.parts.length), x]; }).sort(function (a, b) { return b[0] - a[0] || a[1].total - b[1].total; })[0];
  if (hit && act === "smaller" && locks.some(function (p) { return p.type === "speaker"; })) hit = null;
  if (!hit) { if (act === "warm" || act === "detail") return { advice: act }; if (act === "quiet") return { advice: "quiet" }; return { fail: act, why: locks.length ? [["lock"]] : q.budget && act !== "cheaper" && act !== "minus20" ? [["budget"]] : [["none"]] }; }
  var y = finish(hit[1], act === "quiet" ? nq : q); var dd = diff(cur, y); return { trade: trade, alt: !proven(dd) && y.total > cur.total + 1 && ["amp", "speakers", "sub", "brand"].indexOf(act) > -1, sys: y, diff: dd, over: q.budget && y.total > q.budget + .5 ? y.total - q.budget : 0 };
}
/* How far a system can grow without replacing its main box. */
function growth(x) {
  var a = x.parts[0];
  if (a.type === "avr") { var l = layout(x.layout) || { ear: x.layout ? parseInt(x.layout, 10) : 3, h: 0 }, free = (val(a, "amps") || 0) - l.ear - (l.h || 0), pre = parseInt(val(a, "pre"), 10) || 0; return Math.max(0, Math.min(2, free / 2)) + (pre >= 5 ? 1 : pre >= 2 ? .5 : 0); }
  if (a.type === "amp") return (has(a, "outputs", "sub") || has(a, "outputs", "pre") ? 1 : 0) + (has(a, "inputs", "main_in") ? .5 : 0);
  if (a.type === "active") return val(a, "sub_out") || has(a, "outputs", "sub") ? .5 : 0;
  return 0;
}
function future(x, q) {                                // one honest sentence about the next step
  var a = x.parts[0], sub = x.parts.some(function (p) { return p.type === "sub"; }) || !!val(a, "sub");
  if (a.type === "avr") { var n = (val(a, "amps") || 0) - (x.layout ? parseInt(x.layout, 10) : 3); var ears = x.layout ? parseInt(x.layout, 10) : 3; return !sub && q.nb !== "yes" ? f("fu_sub", "ok") : n > 1 && ears < 5 && q.sides !== "none" && film(q) ? f("fu_surr", "ok", { n: n }) : n > 1 && ears >= 5 && q.ceil !== "no" && film(q) && !/^\d+\.\d+\.\d/.test(x.layout || "") ? f("fu_height", "ok", { n: n }) : parseInt(val(a, "pre"), 10) >= 2 ? f("fu_pre", "ok") : f("fu_swap", "ok"); }
  if (a.type === "amp") return has(a, "outputs", "sub") || has(a, "outputs", "pre") ? f("fu_amp_sub", "ok") : full(a, "outputs") ? f("fu_amp_parts", "ok") : f("fu_amp_unk", "ok");
  if (a.type === "active") return val(a, "sub_out") || has(a, "outputs", "sub") ? f("fu_act_sub", "ok") : f("fu_act", "ok");
  return f("fu_bar", "ok");
}
/* Facts we would like to have and do not. Shown, never hidden. */
var WANT = { speaker: ["sens", "znom", "zmin", "fr"], amp: ["w8", "w4", "inputs", "outputs", "mains"], avr: ["amps", "w8", "eq", "pre", "mains"], sub: ["fr", "rms", "mains"], active: ["inputs", "fr", "mains"], soundbar: ["inputs", "channels", "mains"] };
function unknowns(p) { return (WANT[p.type] || []).filter(function (k) { return !known(p, k) && !(k === "fr" && known(p, "f6")); }); }
/* How sure we are, and why. It rates the evidence, not the product. */
function confidence(parts, finds, q) {
  var why = [], bad = 0, key = 0, have = 0, src0 = { maker: 0, shop: 0, press: 0 };
  parts.forEach(function (p) { var w = WANT[p.type] || []; key += w.length; have += w.length - unknowns(p).length; if (p.src[0]) src0[p.src[0].k] = (src0[p.src[0].k] || 0) + 1; });
  var sp = parts.filter(function (p) { return p.type === "speaker" && p.role !== "center"; })[0], a = parts[0];
  if (sp && sensRange(sp) && (sensRange(sp).vague || sensRange(sp).conflict)) { why.push("cf_sens"); bad++; }
  if (ampPower(a) && /ONE channel|headline|condition not|load not stated/.test(ampPower(a).c)) { why.push("cf_power"); bad++; }
  if (finds.some(function (x) { return /^mains_(same|reg|ver|psu|ask|unk|other|mixed)$/.test(x.code); })) { why.push("cf_mains"); bad += .5; }
  if (parts.some(function (p) { var z = price(p, q.cur, q.own, q.fx, q.country); return z.kind === "est"; })) { why.push("cf_price"); bad += .5; }
  if (finds.some(function (x) { return x.level === "unk"; })) { why.push("cf_unk"); bad += 2; }
  if (!q.dist) { why.push("cf_dist"); bad += .5; } if (!q.goal) { why.push("cf_goal"); bad += .5; } if (!q.sides && film(q) && a.type === "avr") { why.push("cf_sides"); bad += .5; } if (!q.open && !q.size && parts.some(function (p) { return p.type === "sub"; })) { why.push("cf_room"); bad += .25; }
  var fw = finds.fit || []; fw.forEach(function (k) { if (why.indexOf(k) < 0 && /^cf_(zmin|rated|multi)$/.test(k)) { why.push(k); bad += PW[k]; } });
  if (key && have / key < .6) { why.push("cf_few"); bad++; }
  return { level: bad >= 2.5 ? "low" : bad >= 1 ? "mid" : "high", why: why, have: have, key: key, src: src0 };
}
/* What the answers about the room mean in practice. */
function roomTips(q, parts) {
  var o = [], sp = (parts || []).filter(function (p) { return p.type === "speaker" || p.type === "active"; })[0], sub = (parts || []).some(function (p) { return p.type === "sub" || val(p, "sub"); });
  if (sp && /rear/.test(val(sp, "port") || "")) o.push("rt_port");
  if (q.open === "yes") o.push(sub ? "rt_open_sub" : "rt_open"); if (q.sofa === "wall") o.push("rt_wall"); if (q.soft === "no") o.push("rt_hard"); if (q.dist && q.dist > 4) o.push("rt_far"); if (q.nb === "yes" && sub) o.push("rt_nb"); if ((q.seats === "few" || q.seats === "many") && q.use !== "music" && q.goal !== "music") o.push("rt_seats"); return o;
}
function ids(x) { return x.parts.map(function (p) { return p.id; }).join("+"); }
/* Series name, so that a centre or surround is only matched with its own family. */
var SERIES = [/^(Prime|Ultra Evolution|Ultra|Reserve|Signature Elite|Monitor XT|Stage|Studio|LS50|Debut 3\.0|Debut Reference 3\.0|Debut Reference|Debut 2\.0|Uni-Fi 2\.0|Bronze|Silver|Gold|Platinum|Diamond 12|Evo5|Rubikore|Emit|Evoke|Contour|Confidence|Aria Evo X|Theva|Kanta|Sopra|Lumina|Sonetto|Borea|Solstice|Magellan|Motion XT|Motion|Founder|Persona|Premier|Prestige|Concert Element|C 60|1961|1723|1610|1528|Opticon|Solano 2\.0|Vela 2\.0|Signature|Monitor S|Response|twenty5|Prodigy|Concept|RP-\d|R-\d|LX-|30\d\dc|50\d\d|F30\d|F50\dE|F5E|F55E|AE30|AE50|AE10|Spirit|Cinema M|Radia R|Reference|Aura|Q|R).*$/];
var FAMILY = [[/^(60\d|HTM6) S3/, "600 S3"], [/^(70\d|HTM7\d) S3/, "700 S3"], [/^80\d D4/, "800 D4"], [/^(A\d\.2|AC\d)/, "A-Line"], [/^(D\d\.2|DC1|DS1)/, "D-Line"], [/^(SCM|C[13]C)/, "ATC"], [/^RP-/, "RP"], [/^R-/, "R-"], [/^30\d\dc/, "3000"], [/^50\d\d$/, "5000"], [/^F30\d/, "F300"], [/^F(50\dE|5E|55E)/, "F500E"]];
function line(p) { for (var i = 0; i < FAMILY.length; i++) if (FAMILY[i][0].test(p.model)) return p.brand + FAMILY[i][1]; return p.model.replace(SERIES[0], "$1").replace(/ Meta$/, ""); }
function cheapest(all, q) {
  var m = null; all.forEach(function (p) { if (p.type !== "soundbar" || p.old) return; var x = price(p, q.cur, q.own, q.fx, q.country); if (x.v != null && (!m || x.v < m.v)) m = { p: p, v: x.v }; }); return m;
}

/* ---- bass figures: one rule for the comparison, the recommendations and the change buttons ----
   Two figures are compared directly only when tolerance and place of measuring are the same and stated. Otherwise a very large gap may still say "likely lower"; a small one says nothing. */
function bassWay(p) {                               // {hz, tol, room} : how the maker measured
  var k = val(p, "fr") ? "fr" : known(p, "f6") ? "f6" : known(p, "f3") ? "f3" : null; if (!k) return null; var c = cond(p, k) || "", t = /-10/.test(c) ? 10 : /-6/.test(c) || k === "f6" ? 6 : /[±-]\s?3/.test(c) || k === "f3" ? 3 : null;
  return { hz: lowest(p), tol: t, room: /in-room|in room/.test(c), c: c };
}
function lowFair(p) { var w = bassWay(p); return w ? w.hz * (w.tol === 3 ? 1 : w.tol === 6 ? 1.2 : w.tol === 10 ? 1.4 : 1.2) * (w.room ? 1.15 : 1) : null; }      // rough allowance, used only inside the score
function bassCmp(a, b) {                            // b against a: {r: 'lower'|'higher'|'equal'|'likely_lower'|'likely_higher'|'unclear'|'none'}
  var x = a && bassWay(a), y = b && bassWay(b); if (!x || !y) return { r: "none" }; if (a === b) return { r: "equal", a: x.hz, b: y.hz, ca: x.c, cb: y.c };
  var h = Math.max(20, x.hz), l = Math.max(20, y.hz), fair = x.tol && x.tol === y.tol && x.room === y.room, d = { a: x.hz, b: y.hz, ca: x.c, cb: y.c };
  if (fair) d.r = l < h * .92 ? "lower" : l > h * 1.08 ? "higher" : "equal"; else { var p = Math.max(20, lowFair(a)), q = Math.max(20, lowFair(b)); d.r = q * 1.5 <= p ? "likely_lower" : p * 1.5 <= q ? "likely_higher" : "unclear"; } return d;
}
/* Explanations are written from the parts that are there, never from the kind of system. */
function partsWhy(x) {
  var m = x.m || metrics(x), o = []; if (x.kind === "bar") o.push("pw_bar"); if (x.kind === "act") o.push("pw_act"); if (x.kind === "st") o.push("pw_st"); if (x.kind === "th") o.push("pw_th");
  if (x.kind === "th" && m.voice) o.push("pw_center"); if (x.kind === "th" && m.ears >= 5) o.push("pw_surr"); if (m.heights) o.push("pw_height"); if (m.subs === 1 && x.kind !== "bar") o.push("pw_sub"); if (m.subs > 1) o.push("pw_subs"); return o;
}
function partsCon(x) { var m = x.m || metrics(x); return x.kind === "bar" ? "pc_bar" : x.kind === "act" ? "pc_act" : x.kind === "st" ? "pc_st" : !m.voice ? "pc_th_nocenter" : m.ears >= 5 ? "pc_th5" : "pc_th3"; }
function losses(a, b) {                             // what a cinema system would lose in kind, not in degree
  var x = a.m || metrics(a), y = b.m || metrics(b), o = []; if (x.voice && y.voice !== true) o.push("ls_center"); if (x.ears >= 5 && (y.ears || 2) < 5) o.push("ls_surr"); if (x.heights && !y.heights) o.push("ls_height"); if (x.kind === "th" && y.kind !== "th") o.push(y.kind === "bar" ? "ls_bar" : "ls_stereo"); if (x.sub && !y.sub) o.push("ls_sub"); return o;
}
var PROOF = ["df_deeper", "df_likely", "df_louder", "df_voice", "df_round", "df_sub", "df_cal", "df_height"];
function proven(d) { return d.up.some(function (z) { return PROOF.indexOf(z.code) > -1; }); }

/* ==== "My current system": components with a role, a number and, only if known, a model ====
   rig: { kind, items: [{ role, n, p: product|null, own, keep }] }. The number of speakers never decides their roles: the roles are stated and shown. */
var ROLES = { front: ["speaker", ["bookshelf", "tower", "onwall"]], center: ["speaker", ["center"]], surr: ["speaker", ["surround", "bookshelf", "onwall", "tower"]], rear: ["speaker", ["surround", "bookshelf", "onwall", "tower"]], wide: ["speaker", ["bookshelf", "surround", "onwall", "tower"]], height: ["speaker", ["height", "surround", "onwall", "bookshelf"]], other: ["speaker", ["bookshelf", "tower", "onwall", "surround", "height"]], cd: ["player"], sub: ["sub"], avr: ["avr"], proc: ["avr"], amp: ["amp"], power: ["amp"], pre: ["amp"], bar: ["soundbar"], active: ["active"], streamer: ["streamer"], dac: ["dac"], tt: ["turntable"], phono: ["phono"], player: ["player"], tv: ["tv", "projector"], calib: ["calib"] };
var EARS = ["front", "center", "surr", "rear", "wide"];
var KINDS = { tv: [["tv", 1]], bar: [["bar", 1]], stereo: [["amp", 1], ["front", 2]], cinema: [["avr", 1], ["front", 2]], combo: [["avr", 1], ["amp", 1], ["front", 2]], active: [["active", 1]], hybrid: [["avr", 1], ["front", 2]], other: [], unk: [] };
var SETUPS = ["2.0", "2.1", "2.2", "3.0", "3.1", "3.2", "4.0", "4.1", "5.1", "5.2", "5.1.2", "5.1.4", "5.2.4", "7.1", "7.2", "7.1.2", "7.1.4", "7.2.4", "9.1.4", "9.2.4"];
function rolesOf(id) { var a = id.split(".").map(Number), e = a[0]; return { front: 2, center: e % 2, surr: e >= 4 ? 2 : 0, rear: e >= 6 ? 2 : 0, wide: e >= 8 ? 2 : 0, sub: a[1] || 0, height: a[2] || 0 }; }
function count(rig, r) { return (rig && rig.items || []).reduce(function (s, i) { return s + (i.role === r ? i.n || 1 : 0); }, 0); }
function rigName(rig) { var e = EARS.reduce(function (s, r) { return s + count(rig, r); }, 0), h = count(rig, "height"); return e ? e + "." + count(rig, "sub") + (h ? "." + h : "") : ""; }
function first(rig, r) { var l = (rig && rig.items || []).filter(function (i) { return i.role === r; }); return l.filter(function (i) { return i.p; })[0] || l[0] || null; }
function allOf(rig, r) { return (rig && rig.items || []).filter(function (i) { return i.role === r; }); }
function parse(id) { var a = id.split(".").map(Number); return { id: id, ear: a[0], w: a[1] || 0, h: a[2] || 0 }; }
function seated(rig) { return rig && rig.items && rig.items.length; }

/* ---- several subwoofers ---- */
function subsRel(rig) {                            // 'same' | 'mixed' | 'unsure' : a number alone never says that they are alike
  var l = allOf(rig, "sub"), n = count(rig, "sub"), ps = l.map(function (i) { return i.p; }); if (n < 2) return null;
  if (ps.every(Boolean)) return ps.every(function (p) { return p === ps[0]; }) ? "same" : "mixed"; if (l.some(function (i) { return i.rel === "mixed"; })) return "mixed"; if (l.some(function (i) { return i.rel === "same"; }) && ps.filter(Boolean).length === 0) return "same"; return "unsure";
}
function subsCheck(rig, q) {                        // facts first, then what cannot be known without measuring
  var l = allOf(rig, "sub"), n = count(rig, "sub"), r = first(rig, "avr") || first(rig, "proc"), o = [], ps = l.map(function (i) { return i.p; }); if (n < 2) return o;
  var rel = subsRel(rig), same = rel === "same", a = ps[0], b = ps.filter(function (p) { return p && p !== a; })[0];
  if (same) o.push(f("ms_same", "ok", { n: n }));
  else if (rel === "unsure") o.push(f("ms_unsure", "unk", {}));
  else if (ps.some(function (p) { return !p; })) o.push(f("ms_unknown", "cond", {}));
  else { o.push(f("ms_mixed", "cond", {})); var c = bassCmp(a, b); o.push(c.r === "lower" || c.r === "higher" ? f("ms_low", "cond", { a: c.a, b: c.b, who: a.brand + " " + a.model, other: b.brand + " " + b.model }) : f("ms_low_unk", "cond", { a: c.ca || "–", b: c.cb || "–" })); if (known(a, "box") && known(b, "box") && val(a, "box") !== val(b, "box")) o.push(f("ms_box", "cond", {})); }
  if (r && r.p) {
    var out = val(r.p, "subs"), m = val(r.p, "subout"), s = src(r.p, "subs"), s2 = src(r.p, "subout");
    if (!out) o.push(f("ms_out_unk", "unk", {})); else if (out < n) o.push(f("ms_out_few", "cond", { n: n, out: out }, s)); else o.push(f("ms_out_ok", "ok", { n: n, out: out }, s));
    o.push(m === "own" ? f("ms_own", "ok", {}, s2) : m === "same" ? f(same ? "ms_copy" : "ms_copy2", same ? "ok" : "cond", {}, s2) : f("ms_mode_unk", "unk", {}));
    var e = (val(r.p, "eq") || []).join(" "); if (m === "own" && /XT32/.test(e)) o.push(f("ms_cal", "ok", {}, src(r.p, "eq"))); else if (/Bass Control/.test(e)) o.push(f("ms_dbc", "cond", {}, src(r.p, "eq")));
  } else if (first(rig, "amp") && !r) o.push(f("ms_stereo", "cond", {})); else o.push(f("ms_out_unk", "unk", {}));
  o.push(f("ms_measure", "cond", {})); return o;
}
/* ---- THE MATCH FINDER (31.12.2026): boxes for speakers that are already there ----
   groups [{p: speaker, n: how many play together}], lay = layout the box must decode and power ("" = stereo).
   A box that fails electrically, is under the maker's advised power, cannot reach the chosen level or lacks a socket the visitor needs is out before any score exists.
   Score: technical match 55, needs 20, room 15, price 10. Confidence is worked out apart and shown apart. */
var FW = { tech: 55, need: 20, room: 15, price: 10 };
var SOCKS = { tv: ["earc", "arc", "optical"], tt: ["phono", "phono_mm", "phono_mc"], pc: ["usb"], phone: ["bt", "net"], streamer: ["line", "xlr", "coax", "optical"], cd: ["line", "coax", "optical"], player: ["hdmi", "optical", "line"] };
function sockOf(p, k) { return SOCKS[k].some(function (z) { return has(p, "inputs", z); }) || p.type === "avr" && (k === "player" || k === "streamer" || k === "cd") ? "yes" : full(p, "inputs") ? "no" : "unk"; }
function featOf(p, k) {
  if (k === "sub") return val(p, "subs") || has(p, "outputs", "sub") || has(p, "outputs", "pre") ? "yes" : full(p, "outputs") ? "no" : "unk"; if (k === "stream") return has(p, "inputs", "net") ? "yes" : full(p, "inputs") ? "no" : "unk";
  if (k === "cal") return calRank(p) > 0 ? "yes" : "unk"; var h = headOut(p); return h ? "yes" : h === false ? "no" : "unk";
}
function specOf(groups) {                           // what to look for on any data sheet, also when nothing of ours fits
  var o = { z: 8, zm: null, w: null, wm: null }; groups.forEach(function (g) { var z = val(g.p, "znom"), m = val(g.p, "zmin"), r = val(g.p, "ampw"), e = Math.min(m ? m / DIP : 99, z || 99); if (e < 99) o.z = Math.min(o.z, e >= 7.5 ? 8 : e >= 5.5 ? 6 : 4); if (m) o.zm = o.zm ? Math.min(o.zm, m) : m; if (r) { o.w = Math.max(o.w || 0, r[0]); if (r[1]) o.wm = o.wm ? Math.min(o.wm, r[1]) : r[1]; } }); return o;
}
var TIE = 3;                                        // scores closer than this are equal for our figures, and are shown as equal (Ash, 1.1.2027)
function ties(s) { var t = s.map(function (x) { return Math.abs(s[0] - x) < TIE; }); return t.filter(Boolean).length > 1 ? t : s.map(function () { return false; }); }
function matchBox(c, q, groups, lay) {              // q {types: 'amp'|'avr'|'any'|'power', budget (for the box only), cur, own, fx, country, dist, loud, open, size, soft, srcs[], feat[], brands[], ban[], skip[]}
  var t = q.types || "amp", out = { load: 0, power: 0, data: 0, level: 0, layout: 0, sock: 0, mains: 0, price: 0, over: 0 }, hit = [], nopr = [], dear = null, tried = 0, srcs = (q.srcs || []).filter(function (k) { return SOCKS[k]; }), need5 = lay && layout(lay), bigR = q.open === "yes" || q.size === "l" || q.dist > 4;
  if (!groups.length) return { picks: [], out: out, tried: 0, nopr: [], over: null, spec: specOf([]) };
  usable(c).forEach(function (p) {
    if (t === "power" ? p.type !== "amp" || p.kind !== "power" : p.kind || (t === "any" ? p.type !== "amp" && p.type !== "avr" : p.type !== t)) return; if (p.old || val(p, "ch") === 1 || (q.ban || []).indexOf(p.brand) > -1 || (q.skip || []).indexOf(p.id) > -1) return; tried++;
    var ds = groups.map(function (g) { return drive(p, g.p, q.dist, q.loud, q, g.n); }), bad = ds.filter(function (d) { return d.fit.block; })[0], n = groups.reduce(function (s, g) { return s + g.n; }, 0);
    if (bad) { var k = bad.fit.codes; out[k.some(function (z) { return /^(load_|z_low)/.test(z); }) ? "load" : k.indexOf("w_low") > -1 ? "power" : "data"]++; return; } if (ds.some(function (d) { return d.fit.short; })) return void out.level++;
    var lf = need5 && (need5.ear > 2 || need5.h) ? avrLayout(p, lay) : null; if (lf && (lf.verdict === "no" || lf.verdict === "need" || lf.verdict === "unk")) return void out.layout++;
    var sk = srcs.map(function (k) { return { k: k, s: sockOf(p, k) }; }), ft = (q.feat || []).map(function (k) { return { k: k, s: featOf(p, k) }; }); if (sk.some(function (z) { return z.s === "no"; })) return void out.sock++; if (!plugOk(p, q.country)) return void out.mains++;
    var x = price(p, q.cur, q.own, q.fx, q.country), mc = p.type === "avr" ? multi(p, n, ds) : null, low = Math.min.apply(null, ds.map(function (d) { return d.fit.score; })), notes = [], m = mains(p, q.country);
    ds.forEach(function (d, i) { d.findings.forEach(function (z) { if (i && z.level === "ok") return; notes.push(i ? Object.assign({ of: groups[i].p }, z) : z); }); }); if (mc) notes.push(mc); if (lf) notes = notes.concat(lf.findings.filter(function (z) { return z.level !== "ok"; }));
    var wish = sk.concat(ft), cal = calRank(p), L = ds[0].level, head = L ? (L.lo + L.hi) / 2 - (NEED[q.loud] || NEED.mid) : 0, y = { p: p, x: x, notes: notes, mains: m, level: L, socks: wish, verdict: worst(ds.map(function (d) { return { level: d.verdict }; }).concat(mc ? [{ level: mc.level }] : [])) };
    y.comp = { tech: clamp((.6 * ds[0].fit.score + .4 * low) / 100 * (mc ? { mc_ok: 1, mc_half: .95, mc_load: .9, mc_unk: .85 }[mc.code] : 1)), need: wish.length ? mean(wish.map(function (z) { return [z.s === "yes" ? 1 : z.s === "unk" ? .45 : 0, 1]; })) * ((q.brands || []).length && q.brands.indexOf(p.brand) < 0 ? .7 : 1) : (q.brands || []).length ? q.brands.indexOf(p.brand) > -1 ? 1 : .4 : .7,
      room: ["open", "size", "soft"].some(function (k) { return q[k]; }) ? clamp((bigR ? .35 + clamp(head / 10) * .5 : .7) + (cal ? .15 * cal : 0)) : null, price: x.v == null ? null : clamp(1 - .7 * x.v / (q.budget || Math.max(3000 * (rate(q.fx, q.cur) || 1), x.v))) };
    if (p.type === "avr" && n > 2 && notes.some(function (z) { return /^load_(dip|set|phase)$/.test(z.code); }) && known(p, "pre")) { var po = parseInt(val(p, "pre"), 10) >= 2; notes.push(f(po ? "mc_pre" : "mc_nopre", po ? "ok" : "cond", { pre: val(p, "pre") }, src(p, "pre"))); y.comp.tech = clamp(y.comp.tech + (po ? .06 : -.03)); }      // a demanding load: can a separate amplifier take over the front pair later?
    var s = 0, w = 0; Object.keys(FW).forEach(function (k) { if (y.comp[k] != null) { s += y.comp[k] * FW[k]; w += FW[k]; } }); y.score = s / w * 100 - (m && m.level === "unk" ? 4 : 0); y.fit = y.comp.tech * 100;
    var why = [].concat.apply([], ds.map(function (d) { return d.fit.why; })); if (mc && mc.code !== "mc_ok") why.push("cf_multi"); if (wish.some(function (z) { return z.s === "unk"; })) why.push("cf_sock"); if (x.kind === "est") why.push("cf_price"); if (m && !/^mains_(ok|uni|sel|home)$/.test(m.code)) why.push("cf_mains"); y.conf = sure(why); if (y.verdict !== "ok" && y.conf.level === "high") y.conf.level = "mid";
    if (x.v == null) { nopr.push(y); return void out.price++; } if (q.budget && x.v > q.budget) { out.over++; if (!dear || x.v < dear.x.v) dear = y; return; } hit.push(y);
  });
  if (!q.budget) { var cap = Math.max(3000 * (rate(q.fx, q.cur) || 1), 2 * Math.max.apply(null, groups.map(function (g) { return price(g.p, q.cur, q.own, q.fx, q.country).v || 0; }))), near = hit.filter(function (y) { return y.x.v <= cap; }); if (near.length) hit = near; }      // no budget given: a 15,000 amplifier is no answer for 150 speakers (1.1.2027). Typing a budget lifts the cap
  var ord = function (a, b) { return b.score - a.score || a.x.v - b.x.v || (a.p.id < b.p.id ? -1 : 1); }; hit.sort(ord); nopr.sort(ord); var picks = [], CR = { high: 2, mid: 1, low: 0 }, LV = function (y) { return Math.min.apply(null, y.notes.map(function (z) { return { level_top: 1, level_edge: 2 }[z.code] || 3; })); };      // LV: reserve at the seat. Better papers never lift an amplifier over one with more proven reserve
  while (picks.length < 3) {                        // the best left; between scores within three points, which our figures cannot really tell apart, the better documented one
    var left = hit.filter(function (y) { return picks.indexOf(y) < 0 && y.score > hit[0].score - 20; }), other = left.filter(function (y) { return picks.every(function (z) { return z.p.brand !== y.p.brand; }); }); if (!left.length) break;
    if (other.length && other[0].score > left[0].score - 12) left = other; var ev = picks.length ? other.filter(function (y) { return Math.abs(y.score - picks[0].score) < TIE; }) : []; if (ev.length) left = ev; picks.push(left.reduce(function (m, y) { return y.score > left[0].score - (m.conf.level === "low" ? 10 : 3) && CR[y.conf.level] > CR[m.conf.level] && LV(y) >= LV(m) ? y : m; }, left[0]));      // low confidence never leads while a better documented model fits nearly as well
  }
  var tie = ties(picks.map(function (y) { return y.score; })); picks.forEach(function (y, i) { y.tie = tie[i]; }); picks = picks.filter(function (y) { return y.tie; }).concat(picks.filter(function (y) { return !y.tie; }));      // the ties stand together
  return { even: tie.some(Boolean) ? hit.filter(function (y) { return Math.abs(y.score - picks[0].score) < TIE; }).length : 0, picks: picks, fits: hit.length, tried: tried, out: out, nopr: nopr.slice(0, 3), over: picks.length ? null : dear, spec: specOf(groups), w: FW };
}
/* "I have speakers, find me a matching amplifier." Only the amplifier: nothing else is added. */
function ampFor(c, q) { var s = q.spk; if (!s) return { ask: "spk", picks: [] }; if (s.type === "active") return { active: true, picks: [] }; var r = matchBox(c, q, [{ p: s, n: 2 }], ""); r.missing = ["znom", "zmin", "sens", "ampw"].filter(function (k) { return !known(s, k); }); r.closed = (!known(s, "znom") && !known(s, "zmin") && !known(s, "compat")) || !known(s, "sens"); return r; }
/* The amplifiers and speakers of a described system. kind: fail = proven mismatch, open = not proven (load), data = a figure is missing in our sources. */
function feeder(rig, k) { var r = first(rig, "avr") || first(rig, "proc"), a = first(rig, "amp"), pw = first(rig, "power"), pre = first(rig, "pre"); return k === "front" ? a || pw || r || pre : r && r.role === "proc" || !r ? pw || r || a : r; }
function alone(k, s) { return k === "center" || s.n === 1 ? 1 : 2; }
function fitRig(rig, q) {
  var g = [], r = first(rig, "avr"); if (rig && rig.items && !first(rig, "bar") && !first(rig, "active")) EARS.concat("height").forEach(function (k) { allOf(rig, k).forEach(function (s) { var b = feeder(rig, k); if (b && b.p && s.p && s.p.type === "speaker" && !noPower(b.p) && /^(amp|avr)$/.test(b.p.type)) g.push({ role: k, item: s, box: b, d: drive(b.p, s.p, q.dist, q.loud, q, alone(k, s)) }); }); });
  var bad = g.filter(function (z) { return z.d.fit.block; }), fail = bad.some(function (z) { return z.d.fit.fail; }), hard = bad.filter(function (z) { return z.d.fit.fail || z.d.fit.codes.some(function (k) { return /^(z_low_unk|load_hard)$/.test(k); }); }), own = r ? g.filter(function (z) { return z.box === r; }) : [], n = r ? EARS.concat("height").reduce(function (s, k) { return s + (feeder(rig, k) === r ? count(rig, k) : 0); }, 0) : 0;
  return { groups: g, bad: hard.length ? hard : bad, block: bad.length > 0, kind: fail ? "fail" : hard.length ? "open" : bad.length ? "data" : "", mc: r && r.p && own.length ? multi(r.p, n, own.map(function (z) { return z.d; }).concat(own.reduce(function (s, z) { return s + (z.item.n || 1); }, 0) < n ? [null] : [])) : null };
}
/* ---- the whole chain of a system, model by model; without a model only what holds in general ---- */
function rigCheck(rig, q) {
  var o = [], r = first(rig, "avr") || first(rig, "proc"), a = first(rig, "amp"), pw = first(rig, "power"), bar = first(rig, "bar"), act = first(rig, "active"), pre = first(rig, "pre"), box = r || a || bar || act || pre, R = r && r.p, A = a && a.p, B = box && box.p, fr = first(rig, "front"), ears = EARS.reduce(function (s, k) { return s + count(rig, k); }, 0), need = ears + count(rig, "height");
  function put(t, x, y, list) { if (list && list.length) o.push({ k: t, a: x, b: y, f: list }); }
  function gen(c, lv) { return [f(c, lv || "unk", {})]; }
  if (!box) { if (pw) put("box", null, pw, gen("rg_power_pre", "need")); else if (fr) put("box", null, fr, gen("rg_no_amp", "need")); return { steps: o, verdict: o.length ? worst([].concat.apply([], o.map(function (z) { return z.f; }))) : "unk", need: null }; }
  allOf(rig, "tv").forEach(function (t) { put("src", t, box, B ? (t.p && t.p.type === "projector" ? projTo(t.p, B) : tvTo(t.p || generic("tv"), B)).findings : gen("rg_tv")); });
  allOf(rig, "player").forEach(function (t) { put("src", t, box, B && t.p ? playerTo(t.p, B).findings : gen("rg_player")); });
  ["streamer", "dac", "phono", "cd"].forEach(function (k) { allOf(rig, k).forEach(function (t) { var d = a && !(r && k === "phono") ? a : box; put("src", t, d, d.p && t.p ? srcTo(t.p, d.p).findings : gen("rg_line")); }); });
  allOf(rig, "tt").forEach(function (t) { var ph = first(rig, "phono"), d = a || box; put("src", t, ph || d, ph ? gen("rg_tt_phono", "ok") : d.p ? ttTo(t.p || generic("turntable"), d.p).findings : gen("rg_tt")); });
  ["pc", "phone", "builtin"].forEach(function (k) { if ((q.srcs || []).indexOf(k) > -1) put(k, null, box, B && k !== "builtin" ? check({ source: k, box: B }).steps[0].r.findings : gen("rg_" + k, "ok")); });
  if (r && a) put("hybrid", r, a, R && A ? hybrid(R, A).findings : gen("rg_hybrid", "cond"));
  if (r && pw) put("hybrid", r, pw, R ? [known(R, "pre") ? parseInt(val(R, "pre"), 10) >= 2 ? f("hy_pre", "ok", { pre: val(R, "pre") }, src(R, "pre")) : f("hy_no_pre", "no", { pre: val(R, "pre") }, src(R, "pre")) : f("hy_pre_unk", "unk", {})] : gen("rg_hybrid", "cond"));
  EARS.concat("height").forEach(function (k) { allOf(rig, k).forEach(function (s) {
    var d = feeder(rig, k); if (!d || bar || act) return; if (d.p && s.p) put("spk", d, s, (spkTo(d.p, s.p) || drive(d.p, s.p, q.dist, q.loud, q, alone(k, s))).findings); else put("spk", d, s, gen("rg_spk")); }); }); var rf = fitRig(rig, q); if (rf.mc) put("mc", r, null, [rf.mc]);
  if (r && need > 0 && pw && !(pw.p && known(pw.p, "ch"))) put("ch", r, null, [R && val(R, "amps") >= need - (a ? count(rig, "front") : 0) ? f("rg_ch_ok", "ok", { n: need, amps: val(R, "amps") }, src(R, "amps")) : f("rg_ch_pw", "unk", { n: need })]); else if (r && need > 0) { var free = (a ? count(rig, "front") : 0) + (pw ? (val(pw.p || { f: {} }, "ch") || 0) * (pw.n || 1) : 0); if (R) { var am = val(R, "amps"), pc = parseInt(val(R, "proc"), 10) || null; put("ch", r, null, [pc && need > pc ? f("rg_ch_proc", "no", { n: need, proc: pc }, src(R, "proc")) : am == null ? f("rg_ch_unk", "unk", { n: need }) : need - free <= am ? f("rg_ch_ok", "ok", { n: need, amps: am, ext: free }, src(R, "amps")) : f("rg_ch_few", "need", { n: need, amps: am, miss: need - free - am }, src(R, "amps"))]); } else put("ch", r, null, [f("rg_ch_ask", "unk", { n: need })]); }
  allOf(rig, "sub").forEach(function (s) { put("sub", box, s, B ? subTo(B, s.p || { f: {}, src: [], type: "sub" }).findings.concat(s.p ? subFit(s.p, q) || [] : []) : gen("rg_sub")); }); var ms = subsCheck(rig, q); put("subs", null, null, ms);
  if (rig.asm) put("asm", null, null, [f("rg_assumed", "unk", { id: rigName(rig) })]);
  if (pre && pw && !r) put("hybrid", pre, pw, pre.p && known(pre.p, "outputs") && pw.p ? srcTo(pre.p, Object.assign({}, pw.p, { kind: undefined })).findings : gen("rg_pre_pw", "ok"));
  if (count(rig, "other")) put("other", null, null, [f("rg_other", "unk", { n: count(rig, "other") })]);
  if (count(rig, "surr") && q.sides === "none") put("place", null, null, [f("rg_no_side", "cond", {})]); if (q.country !== undefined && q.country) (rig.items || []).forEach(function (i) { var m = !i.own && i.p && mains(i.p, q.country); if (m) put("mains", i, null, [m]); });
  var ask = !B ? box.role : !(a || r || pw) || !fr ? null : !fr.p ? "front" : null, all = [].concat.apply([], o.map(function (z) { return z.f; }));
  return { steps: o, verdict: all.length ? worst(all) : "unk", need: ask, fit: rf };
}
/* ---- one honest answer to one upgrade question ----
   level: yes | maybe | no | ask. "maybe" always comes with the condition, "ask" with the single missing fact. Satisfaction and what the owner loves come before any purchase. */
var ASKS = ["first", "worth", "free", "limit", "sub", "sub2", "center", "surr", "atmos", "power", "stereo", "calib"];
var AREAS = ["stereo", "cinema", "bass", "speech", "detail", "stage", "loud", "comfort", "ease"];
function advise(c, q, rig) {
  var ask = ASKS.indexOf(q.ask) > -1 ? q.ask : "first", sat = q.sat || {}, all = +q.sat0 || 0, love = q.loves || [], r = first(rig, "avr") || first(rig, "proc"), R = r && r.p, a = first(rig, "amp"), A = a && a.p, bar = first(rig, "bar"), act = first(rig, "active"), pw = first(rig, "power"), pre = first(rig, "pre"), W = a || pw, fr = first(rig, "front"), F = fr && fr.p, box = r || a || bar || act || pre || pw, subs = count(rig, "sub"), ears = EARS.reduce(function (s, k) { return s + count(rig, k); }, 0), film = q.use !== "music", D = W ? W.p : R, dr = D && F ? drive(D, F, q.dist, q.loud, q) : null, cal = R ? calRank(R) : null, mic = count(rig, "calib") > 0, rf = fitRig(rig, q);
  var o = { ask: ask, level: "ask", code: "", why: [], free: [], add: null, swap: [], expect: null, conf: "mid", need: null, limits: dr ? dr.findings.slice() : [], keep: [] };
  function done(level, code, why, expect, conf) { o.level = level; o.code = code; o.why = o.why.concat(why || []); o.expect = expect || null; if (conf) o.conf = conf; if (rf.block && !o.fix) { if (rf.kind === "data") o.why.push("aw_fit_data"); else { o.why.push("aw_fix_first"); if (o.level === "yes") o.level = "maybe"; o.keep = o.keep.filter(function (i) { return i !== rf.bad[0].box; }); } if (o.conf === "high") o.conf = "mid"; } if (rig.asm && ["sub", "sub2", "center", "surr", "atmos", "limit", "first", "worth"].indexOf(ask) > -1 && level !== "ask") { o.why.push("aw_assumed"); if (o.conf === "high") o.conf = "mid"; } if (o.swap.length) o.keep = o.keep.filter(function (i) { return o.swap.indexOf(i.role) < 0; }); return o; }
  function low(k) { return sat[k] && sat[k] <= 5; } function high(k) { return !q.force && (sat[k] >= 8 || love.indexOf(k) > -1); } function likes(k) { return sat[k] >= 8 || love.indexOf(k) > -1; }
  function sell(role, near, same, blind) {          // the part we recommend is always named, also when no exact model can be: then with the lowest dated price of its kind
    var own2 = role === "power" || role === "amp", l = blind ? [] : own2 && F ? matchBox(c, Object.assign({}, q, { types: role }), [{ p: F, n: 2 }], "").picks.map(function (z) { return { p: z.p, x: z.x, fit: z }; }) : offers(c, Object.assign({}, q, { fitbox: R }), role, near, same), all1 = l.length ? null : offers(c, q, role, null, false, true)[0]; o.add = { role: role, list: l, same: !!same, from: all1 ? all1.x : null };
  }
  if (r && a) o.limits = o.limits.concat(R && A ? hybrid(R, A).findings : []); if (subs > 1) o.limits = o.limits.concat(subsCheck(rig, q).filter(function (z) { return z.level !== "ok"; })); if (r && R) { var ch = rigCheck(rig, q).steps.filter(function (z) { return z.k === "ch"; })[0]; if (ch && ch.f[0].level !== "ok") o.limits = o.limits.concat(ch.f); }
  o.free = free(ask); if (subs > 1 && ["sub", "sub2", "first", "worth", "limit", "calib"].indexOf(ask) > -1) o.subs = subsRel(rig); (rig.items || []).forEach(function (i) { if (i.keep !== false && i.role !== "tv") o.keep.push(i); });
  function free(k) {
    if (k === "sub" && subs) k = "sub2"; var l = { sub: ["fr_spk_wall", "fr_seat"], sub2: ["fr_sub_pos", "fr_phase", subs > 1 ? "fr_two_subs" : "fr_seat"], center: ["fr_speech", count(rig, "center") ? "fr_center_level" : "fr_triangle"], surr: r ? ["fr_upmix", "fr_calib"] : ["fr_triangle"], atmos: r ? ["fr_upmix", "fr_calib"] : [], power: ["fr_closer"], stereo: ["fr_triangle", "fr_wall"], calib: r ? ["fr_calib"] : ["fr_triangle", "fr_seat"] }[k];
    if (!l) { l = []; if (bar) l = ["fr_speech", "fr_angle", "fr_bar_bass"]; else if (!box) l = ["fr_speech", "fr_night"]; else { l = ["fr_triangle", "fr_wall"]; if (r) l.push("fr_calib"); if (subs) l.push("fr_sub_pos", "fr_phase"); if (subs > 1) l.push("fr_two_subs"); if (count(rig, "center")) l.push("fr_center_level"); } } else if (bar) l = ["fr_speech", "fr_angle"];
    if (r && a && ["first", "free", "calib", "stereo"].indexOf(k) > -1) l.push("fr_hybrid_level"); if (mic && k !== "center" && k !== "power") l.push("fr_rew"); return l;
  }
  if (!seated(rig) || !box && !fr && !count(rig, "tv")) { o.need = "kind"; return done("ask", "ad_need_kind"); }
  if (!box && ask !== "free") { if (!fr) { if (all >= 8 && !q.focus && (ask === "first" || ask === "worth") && !q.force) return done("no", "ad_happy_tv", [], "ex_none", "high"); sell("bar", null, false, true); return done("yes", "ad_tv", [], "ex_tv", "high"); } o.need = "kind"; return done("ask", "ad_need_kind"); }

  /* A mismatch between amplifier and speakers is answered first, whatever was asked about value, limits or power: no other advice may tell the owner to keep that pair as it is (31.12.2026). */
  if (rf.block && rf.kind !== "data" && ["first", "worth", "limit", "power", "stereo"].indexOf(ask) > -1) {
    var bx = rf.bad[0].box, grp = rf.groups.filter(function (z) { return z.box === bx; }), side = function (l) { return l.map(function (z) { return { p: z.item.p, n: alone(z.role, z.item) }; }); }, pn = parseInt(val(bx.p, "pre"), 10) || 0, role = bx.role, mq = Object.assign({}, q, { srcs: (q.srcs || []).concat(["tv", "tt", "streamer", "cd", "player"].filter(function (k) { return count(rig, k); })) }), m = null;
    if (role === "avr" && pn >= 2 && rf.bad.every(function (z) { return z.role === "front"; })) { m = matchBox(c, Object.assign({}, q, { types: "power" }), side(rf.bad), ""); if (m.picks.length) role = "power"; else m = null; }
    if (!m) m = matchBox(c, Object.assign({}, mq, { types: role }), side(grp), role === "avr" ? rigName(rig) : "");
    o.fix = m; o.add = { role: role, list: m.picks.map(function (z) { return { p: z.p, x: z.x, fit: z }; }), same: false, from: null, spec: specOf(side(grp)) }; if (role === bx.role) o.swap = [role]; o.free = ["fr_label", "fr_gentle"]; o.limits = [].concat.apply([], rf.bad.map(function (z, i) { return z.d.findings.filter(function (y) { return y.level !== "ok"; }).map(function (y) { return i ? Object.assign({ of: z.item.p }, y) : y; }); })).concat(rf.mc ? [rf.mc] : []).concat(o.limits.filter(function (z) { return /^(rg_ch|hy_|ms_)/.test(z.code); }));
    return done(rf.kind === "fail" ? "yes" : "maybe", rf.kind === "fail" ? "ad_mismatch" : "ad_unproven", role === "power" ? ["aw_power_only"] : [], "ex_match", m.picks.length ? m.picks[0].conf.level : "low");
  }
  if (ask === "worth" || ask === "first") {
    var bad = AREAS.filter(function (k) { return sat[k] && sat[k] <= (all >= 8 ? 4 : 6); }).sort(function (x, y) { return sat[x] - sat[y]; }), k = q.focus || bad[0];
    if (all >= 8 && !k && !q.force) { o.need = "focus"; return done("no", "ad_happy", ["aw_sat"], "ex_none", "high"); }      // a high overall score only means that we do not go looking; a named area is always answered
    if (!k) { var sh = dr && dr.findings.some(function (z) { return z.code === "level_short"; }); if (sh) k = "loud"; else return done(ask === "worth" ? "no" : "ask", ask === "worth" ? "ad_no_reason" : "ad_need_focus", [], null, all ? "mid" : "low"), o.need = "focus", o; }
    var to = { bass: subs ? "sub2" : "sub", speech: "center", cinema: count(rig, "surr") ? "atmos" : "surr", loud: "power", stereo: a && r ? "calib" : "free", detail: "free", stage: "free", comfort: "free", ease: "ease" }[k];
    if (to === "ease") { o.free = ["fr_ease_cec", "fr_ease_scene"]; done("no", "ad_ease", [], "ex_none", "mid"); } else if (to === "free") done("no", k === "comfort" ? "ad_comfort" : "ad_position", k === "detail" ? ["aw_nodetail"] : [], "ex_free", "mid"); else { var s = advise(c, Object.assign({}, q, { ask: to, wish: q.wish || (to === "sub2" ? "even" : null) }), rig); s.ask = ask; s.via = to; s.focus = k; if (all >= 8 && s.level !== "no") s.why.push("aw_rest"); if (ask === "worth" && s.level === "maybe") s.why.unshift("aw_low_area"); return s; }
    o.focus = k; return o;
  }
  if (ask === "free") return done("no", "ad_free", [], "ex_free", "mid");
  if (ask === "limit") { var hard = o.limits.filter(function (z) { return z.level !== "ok"; }); if (!F || !D) o.need = !D && box ? (W || r || box).role : "front"; return hard.length ? done("info", "ad_limits", [], null, "mid") : done(o.need ? "ask" : "no", o.need ? "ad_need_models" : "ad_no_limit", q.open === "yes" || q.sofa === "wall" || q.soft === "no" ? ["aw_room_limit"] : [], null, o.need ? "low" : "mid"); }
  if (ask === "sub" || ask === "sub2") {
    if (q.nb === "yes") return done("no", subs ? "ad_sub_nb2" : "ad_sub_nb", [], "ex_none", "high"); if (bar) { o.add = { role: "sub", list: [], own: true, from: null }; return done("maybe", "ad_sub_bar", [], null, "mid"); } if (!box) { o.need = "kind"; return done("ask", "ad_need_kind"); }
    if (ask === "sub" && !subs) {
      if (high("bass")) return done("no", "ad_bass_loved", ["aw_loved"], "ex_none", "high"); var link = A || R || act && act.p ? subTo(R || A || act.p, { f: {}, src: [], type: "sub" }) : null; if (link) o.limits = o.limits.concat(link.findings); var lw = F && bassWay(F), deep = lw && lw.tol === 3 && lw.hz <= 35;
      sell("sub"); return done(deep && !film ? "maybe" : "yes", deep && !film ? "ad_sub_deep" : "ad_sub_yes", (q.open === "yes" || q.size === "l" ? ["aw_big"] : []).concat(film ? ["aw_lfe"] : []), "ex_sub", link && link.verdict === "ok" ? "high" : "mid");
    }
    if (subs >= 1 && ask === "sub") o.why.push("aw_have_sub"); var S1 = first(rig, "sub"), w = q.wish, few = R && val(R, "subs") && val(R, "subs") < subs + 1; if (few) o.limits.push(f("ms_out_few", "cond", { n: subs + 1, out: val(R, "subs") }, src(R, "subs")));
    if (subs > 1) return done("no", "ad_sub_enough", [{ same: "aw_subs_same", mixed: "aw_subs_mixed", unsure: "aw_subs_unsure" }[subsRel(rig)]], "ex_measure", "mid"); if (!w) { o.need = "wish"; return done("ask", "ad_need_wish"); }
    if (w === "deep") { if (S1 && S1.p && bassWay(S1.p) && bassWay(S1.p).hz <= 21) return done("no", "ad_deep_there", [], "ex_none", "mid"); o.swap = ["sub"]; sell("sub", S1 && S1.p, false, !(S1 && S1.p)); if (!(S1 && S1.p)) o.need = "sub"; return done("maybe", "ad_deep_one", ["aw_second_not_deeper"], "ex_deep", S1 && S1.p ? "mid" : "low"); }
    if (!(S1 && S1.p)) o.need = "sub"; if (w === "loud") { sell("sub", S1 && S1.p, true, !(S1 && S1.p)); return done("maybe", "ad_loud_two", (q.open === "yes" || q.size === "l" ? ["aw_big"] : []).concat(R && val(R, "subout") === "own" ? ["aw_own_out"] : R && val(R, "subout") === "same" ? ["aw_same_out"] : []), "ex_loud2", "mid"); }
    if (q.seats === "one") { o.need = null; return done("no", "ad_even_one", [], "ex_measure", "mid"); } sell("sub", S1 && S1.p, true, !(S1 && S1.p)); return done("maybe", "ad_even_two", ["aw_two_places"].concat(R && val(R, "subout") === "own" ? ["aw_own_out"] : R && val(R, "subout") === "same" ? ["aw_same_out"] : ["aw_out_unk"]), "ex_even", "mid");
  }
  if (ask === "center") {
    if (count(rig, "center")) return done("no", "ad_center_have", [], "ex_center_free", "high"); if (bar || act && !r) return done("no", "ad_center_bar", [], null, "high"); if (!r) { o.swap = a ? ["amp"] : []; return done("no", "ad_center_avr", high("stereo") ? ["aw_keep_stereo"] : [], null, "high"); } if (q.center === "no") return done("no", "ad_center_place", [], "ex_center_free", "high"); if (!film) return done("no", "ad_center_music", [], "ex_none", "high"); if (high("speech")) return done("no", "ad_speech_loved", ["aw_loved"], "ex_none", "high");
    sell("center", F, false, !F); if (!F) o.need = "front"; return done(low("speech") || q.focus === "speech" ? "yes" : "maybe", "ad_center_yes", ["aw_center_series"].concat(q.seats === "one" ? ["aw_center_one"] : []).concat(high("stereo") ? ["aw_stereo_safe"] : []), "ex_center", F ? "mid" : "low");
  }
  if (ask === "surr") {
    if (count(rig, "surr")) return done("no", "ad_surr_have", [], "ex_measure", "high"); if (!film) return done("no", "ad_surr_music", [], "ex_none", "high"); if (!r) return done("no", "ad_surr_avr", high("stereo") ? ["aw_keep_stereo"] : [], null, "high"); if (q.sides === "none") return done("no", "ad_surr_place", [], "ex_none", "high");
    if (R) { var lay = avrLayout(R, "5.1"); if (lay.verdict !== "ok") o.limits = o.limits.concat(lay.findings); } o.need = !q.sides ? "sides" : !F ? "front" : null; sell("surr", F, false, !F); return done(q.sides === "both" ? "yes" : "maybe", q.sides ? q.sides === "one" ? "ad_surr_one" : "ad_surr_yes" : "ad_surr_ask", (q.sofa === "wall" ? ["aw_surr_wall"] : []).concat(R ? [] : ["aw_avr_unk"]).concat(likes("stereo") ? ["aw_stereo_same"] : []), "ex_surr", q.sides && R ? "high" : "mid");
  }
  if (ask === "atmos") {
    if (count(rig, "height")) return done("no", "ad_atmos_have", [], "ex_measure", "high"); if (!film) return done("no", "ad_surr_music", [], "ex_none", "high"); if (!r) return done("no", "ad_surr_avr", [], null, "high"); if (!count(rig, "surr")) return done("no", "ad_atmos_first", [], "ex_surr", "high"); if (q.ceil === "no") return done("no", "ad_atmos_ceil", [], "ex_none", "mid");
    if (!R) { o.need = r.role; return done("ask", "ad_need_avr"); } var l2 = avrLayout(R, ears + ".1.2"); o.limits = o.limits.concat(l2.findings.filter(function (z) { return z.level !== "ok"; })); if (l2.verdict === "no") return done("no", "ad_atmos_avr", [], null, "high"); if (!q.ceil) o.need = "ceil"; sell("height", F, false, !F); return done(q.ceil === "yes" ? "yes" : "maybe", "ad_atmos_yes", (l2.verdict === "need" ? ["aw_ext_amp"] : []).concat(likes("stereo") ? ["aw_stereo_same"] : []), "ex_atmos", q.ceil ? "mid" : "low");
  }
  if (ask === "power") {
    if (bar || act) return done("no", "ad_power_bar", [], "ex_none", "high"); if (pw && !(D && F)) return done("no", "ad_power_have", [], null, "mid"); if (!F || !D) { o.need = !D ? box.role : "front"; return done("ask", "ad_need_models"); } var lv = dr.findings.filter(function (z) { return /^level/.test(z.code); })[0]; if (!lv) return done("ask", "ad_power_unk", [], null, "low");
    if (lv.code === "level_ok") return done("no", "ad_power_enough", [], "ex_none", sure(dr.fit.why).level); if (R && !A && known(R, "pre") && parseInt(val(R, "pre"), 10) < 2) return done("no", "ad_power_nopre", [], null, "high"); if (pw) return done("no", "ad_power_have", [], null, "mid"); sell("power"); return done("maybe", "ad_power_maybe", ["aw_3db"].concat(low("loud") ? [] : ["aw_not_loud"]), "ex_power", "mid");
  }
  if (ask === "stereo") {
    if (r && pw && !a) return done("no", "ad_power_have", [], null, "mid"); if (r && a) return done("no", "ad_stereo_have", R && A ? [] : ["aw_check_models"], "ex_measure", "mid"); if (!r) return done("no", "ad_stereo_noavr", [], "ex_none", "high"); if (high("stereo")) return done("no", "ad_stereo_loved", ["aw_loved"], "ex_none", "high"); if (!R) { o.need = r.role; return done("ask", "ad_need_avr"); }
    if (known(R, "pre") && parseInt(val(R, "pre"), 10) < 2) return done("no", "ad_stereo_nopre", [], null, "high"); if (!known(R, "pre")) o.limits.push(f("hy_pre_unk", "unk", {})); sell("amp", null, false, true); return done("maybe", "ad_stereo_maybe", ["aw_bypass", "aw_no_figure"], "ex_stereo", "low");
  }
  if (!r && !(A && known(A, "eq"))) return done(mic ? "yes" : "no", mic ? "ad_calib_mic" : "ad_calib_none", [], "ex_measure", "mid"); return done("yes", "ad_calib_yes", (cal && cal < .8 ? ["aw_calib_basic"] : []).concat(a && r ? ["aw_calib_hybrid"] : []).concat(mic ? ["aw_calib_mic"] : []).concat(subs > 1 && R && val(R, "subout") === "same" ? ["aw_same_out"] : []), "ex_calib", R ? "high" : "mid");
}
function offers(c, q, role, near, same, any) {           // up to three concrete parts with a dated price: only the cost of the addition
  if (same && near) { var z = price(near, q.cur, q.own, q.fx, q.country); return [{ p: near, x: z, same: true }]; }
  var t = ROLES[role], l = usable(c).filter(function (p) { return p.type === t[0] && !p.old && ((p.kind || undefined) === { power: "power", pre: "pre", proc: "proc" }[role]) && (!t[1] || t[1].indexOf(p.role) > -1) && plugOk(p, q.country) && !(p.type === "sub" && known(p, "inputs") && val(p, "inputs").join() === "net"); });
  if (role === "surr" && !near) l = l.filter(function (p) { return p.role !== "tower"; }); if (role === "center" && near) l = l.filter(function (p) { return p.brand === near.brand && line(p) === line(near); }); else if ((role === "surr" || role === "height") && near) { var b = l.filter(function (p) { return p.brand === near.brand && (role === "height" ? p.role === "height" : line(p) === line(near) && p.role !== "tower"); }); l = b; } else if (role === "sub" && near) l = l.filter(function (p) { return bassCmp(near, p).r === "lower" || bassCmp(near, p).r === "likely_lower"; });
  if (q.fitbox && t[0] === "speaker") l = l.filter(function (p) { return !drive(q.fitbox, p, q.dist, q.loud, q, role === "center" ? 1 : 2).fit.block; });      // the addition has to suit the receiver that is there
  l = l.map(function (p) { return { p: p, x: price(p, q.cur, q.own, q.fx, q.country) }; }).filter(function (z) { return z.x.v != null && (!q.budget || z.x.v <= q.budget); }).sort(function (u, v) { return u.x.v - v.x.v; });
  if (any) return l.slice(0, 1); if (role === "sub") { var lo = 1e9; l = l.filter(function (z) { var w = lowFair(z.p); if (w == null || w >= lo - 1) return false; lo = w; return true; }); }
  return l.length > 3 ? [l[0], l[l.length >> 1], l[l.length - 1]] : l;
}

/* ---- upgrade: keep / try free / weakest link / next step ---- */
function upgrade(q) {                               // q {goal, items:[products], dist, loud, room..., tried:bool}
  var g = {}, keep = [], free = [], limits = [], next = null; q.items.forEach(function (p) { (g[p.type] = g[p.type] || []).push(p); });
  var a = (g.amp || [])[0], r = (g.avr || [])[0], s = (g.speaker || []).filter(function (x) { return x.role !== "center" && x.role !== "height"; })[0] || (g.speaker || [])[0], c = (g.speaker || []).filter(function (x) { return x.role === "center"; })[0], sub = g.sub || [], b = (g.soundbar || [])[0], act = (g.active || [])[0], box = a || r, cal = !!r || !!(a && known(a, "eq")), tools = (g.calib || []).map(function (x) { return val(x, "use"); });
  var d = box && s ? drive(box, s, q.dist, q.loud, q) : null;
  if (r && a) { var h = hybrid(r, a); limits = limits.concat(h.findings); }
  if (d) limits = limits.concat(d.findings);
  var shortP = d && d.findings.some(function (x) { return x.code === "level_short"; });
  if (q.goal === "speech") {
    free = ["fr_speech", "fr_angle", r && c ? "fr_center_level" : "fr_night"];
    if (b || act) next = "nx_none_until_free"; else if (r && !c) next = q.goal && q.center === "no" ? "nx_phantom" : "nx_center"; else if (r && c) next = "nx_none_calibrate"; else if (a) next = "nx_position"; else next = "nx_bar";
  } else if (q.goal === "bass") {
    free = sub.length ? ["fr_sub_pos", "fr_phase", sub.length > 1 ? "fr_two_subs" : "fr_seat"] : b ? ["fr_bar_bass", "fr_seat"] : ["fr_spk_wall", "fr_seat"];   // no subwoofer: no advice about one
    if (sub.length > 1) next = "nx_none_measure"; else if (sub.length === 1) next = q.nb === "yes" ? "nx_none_nb" : "nx_second_sub"; else if (q.nb === "yes") next = "nx_none_nb_nosub"; else if (b) next = "nx_bar_sub"; else next = box ? "nx_sub" : "nx_unknown";
  } else if (q.goal === "loud") {
    free = ["fr_closer", cal ? "fr_calib" : "fr_triangle"]; next = shortP ? "nx_sens" : d && d.findings.some(function (x) { return x.code === "level_ok"; }) ? "nx_none_power" : box && s && !ampPower(box) ? "nx_unknown_power" : d && d.findings.some(function (x) { return /^level_(edge|top)$/.test(x.code); }) ? "nx_sens" : "nx_unknown";
  } else if (q.goal === "surround") {
    free = r ? ["fr_calib", "fr_upmix"] : ["fr_triangle", "fr_closer"]; var p5 = place(q).filter(function (x) { return x.id === "5.1"; })[0];
    if (p5.level === "no") next = "nx_no_place"; else if (!r) next = "nx_avr"; else next = avrLayout(r, "5.1").verdict === "ok" ? "nx_surrounds" : "nx_unknown";
  } else {                                          // clarity / stereo image / just better
    free = cal ? ["fr_triangle", "fr_wall", "fr_calib"] : ["fr_triangle", "fr_wall"]; next = shortP ? "nx_sens" : box && s ? "nx_none_room" : b ? "nx_stereo" : "nx_unknown";
  }
  var clash = d && d.fit.block && (d.fit.fail || d.fit.codes.some(function (k) { return /^(z_low_unk|load_hard)$/.test(k); })); if (clash) next = "nx_match";
  q.items.forEach(function (p) {
    var bad = clash && p === box ? "kp_match" : shortP && p === box ? "kp_maybe" : p.type === "sub" && q.nb === "yes" ? "kp_quiet" : p.old ? "kp_old" : "kp_yes"; keep.push({ p: p, code: bad });
  });
  if (r && a && s) free.push("fr_hybrid_level");
  if ((tools.indexOf("mic") > -1 || tools.indexOf("software") > -1) && q.goal !== "speech") free.push("fr_rew"); if (tools.indexOf("dsp") > -1 && (sub.length || s)) free.push("fr_dsp");
  return { keep: keep, free: free, limits: limits, next: next, drive: d, eq: r ? val(r, "eq") : null, verdict: worst(limits) };
}

/* ---- check a whole chain ---- */
function check(q) {                                 // q {source:'tv'|'tt'|'pc'|'phone'|'line', src:product|null, box, spk, sub, amp2, dist, loud}
  var steps = [], pj = q.src && q.src.type === "projector", pl = q.src && q.src.type === "player", s = q.src || generic(q.source === "tt" ? "turntable" : q.source === "tv" ? "tv" : "dac"), bx = q.box;
  if (bx && q.source === "tv") steps.push({ a: s, b: bx, r: pj ? projTo(s, bx) : pl ? playerTo(s, bx) : tvTo(s, bx), k: "tv" });
  if (bx && q.source === "tt") { var tr = ttTo(s, bx), ct = q.cart ? cartTo(q.cart, bx) : null; if (ct) { tr.findings = tr.findings.concat(ct); tr.verdict = worst(tr.findings); } steps.push({ a: s, b: bx, r: tr, k: "tt" }); }
  if (bx && (q.source === "pc" || q.source === "phone")) {
    var i = val(bx, "inputs"), c = bx.kind === "power" ? f("need_preamp", "need", {}) : !i ? f("inputs_unk", "unk", {}) : has(bx, "inputs", "usb") ? f("pc_usb", "ok", {}, src(bx, "inputs")) : has(bx, "inputs", "bt") && q.source === "phone" ? f("ph_bt", "ok", {}, src(bx, "inputs")) : has(bx, "inputs", "net") && q.source === "phone" ? f("ph_net", "ok", {}, src(bx, "inputs")) : full(bx, "inputs") ? f("pc_need_dac", "need", {}, src(bx, "inputs")) : f("pc_dig_unk", "unk", {}, src(bx, "inputs"));
    steps.push({ a: s, b: bx, r: { verdict: c.level, findings: [c] }, k: "pc" });
  }
  if (bx && q.source === "line") steps.push({ a: s, b: bx, k: "line", r: q.src ? srcTo(q.src, bx) : powerOnly(bx) || (function () { var ok = has(bx, "inputs", "line") || has(bx, "inputs", "aux"); var x = ok ? f("line_ok", "ok", {}, src(bx, "inputs")) : full(bx, "inputs") ? f("line_none", "no", {}, src(bx, "inputs")) : known(bx, "inputs") ? f("line_unk", "unk", {}, src(bx, "inputs")) : f("inputs_unk", "unk", {}); return { verdict: x.level, findings: [x] }; })() });
  if (q.amp2 && bx && bx.type === "avr") steps.push({ a: bx, b: q.amp2, r: hybrid(bx, q.amp2), k: "hybrid" });
  var feed = q.amp2 || bx;
  if (feed && q.spk) { var t = spkTo(feed, q.spk); steps.push({ a: feed, b: q.spk, r: t || drive(feed, q.spk, q.dist, q.loud, q), k: "spk" }); }
  (q.subs || (q.sub ? [q.sub] : [])).forEach(function (w) { if (bx) { var sr = subTo(bx, w), z = subFit(w, q); if (z) { sr.findings = sr.findings.concat(z); sr.verdict = worst(sr.findings); } steps.push({ a: bx, b: w, r: sr, k: "sub" }); } });
  if (q.country !== undefined && q.local === "yes") { if ([bx, q.amp2].concat(q.subs || [q.sub]).some(function (p) { return p && mains(p, ""); })) steps.push({ a: bx || q.sub, b: bx || q.sub, r: { verdict: "ok", findings: [f("mains_own", "ok", {})] }, k: "mains" }); } else if (q.country !== undefined) [bx, q.amp2, q.spk, q.src].concat(q.subs || [q.sub]).forEach(function (p) { var m = p && mains(p, q.country || ""); if (m) steps.push({ a: p, b: p, r: { verdict: m.level, findings: [m] }, k: "mains" }); });
  var pair = steps.filter(function (x) { return x.k === "spk"; })[0], v = steps.length ? worst(steps.map(function (x) { return { level: x.r.verdict }; })) : "unk";
  return { verdict: v, steps: steps, cross: q.spk && (q.sub || q.subs && q.subs.length) ? crossover(q.spk) : null, clash: !!(pair && pair.r.fit && pair.r.fit.block && q.spk && q.spk.type === "speaker" && !noPower(feed)) };
}

/* ---- compare ---- */
function vol3(p) { var d = val(p, "dim"); return d[0] * d[1] * d[2] / 1e6; }
function compare(items, q) {
  var t = items[0] && items[0].type, same = items.every(function (p) { return p.type === t; }), notes = [], rows = [];
  if (!same) return { same: false, rows: [], notes: [f("cmp_types", "no", {})], gap: null };
  var keys = { speaker: ["sens", "znom", "zmin", "fr", "f6", "ampw", "spl", "box", "port", "dim", "kg"], sub: ["fr", "f6", "rms", "peak", "spl", "box", "drv", "inputs", "dsp", "mains", "dim"], amp: ["w8", "w4", "w2", "wmax", "minload", "ch", "inputs", "outputs", "eq", "mains"], headphone: ["znom"], cartridge: ["design"], projector: ["outputs"], player: ["outputs"], calib: ["use"], avr: ["amps", "proc", "w8", "w4", "eq", "pre", "subs", "inputs", "mains"], soundbar: ["channels", "inputs", "sub", "mains"], active: ["inputs", "fr", "spl", "mains"], dac: ["inputs", "outputs"], streamer: ["inputs", "outputs"], phono: ["inputs", "outputs"], tv: ["outputs"], turntable: ["outputs"] }[t];
  keys.forEach(function (k) { rows.push({ k: k, v: items.map(function (p) { return p.f[k] || null; }) }); });
  var a = items[0], b = items[1];
  if (t === "speaker" && known(a, "sens") && known(b, "sens")) { var ds = val(a, "sens") - val(b, "sens"); notes.push(f(Math.abs(ds) < 1.5 ? "cmp_sens_same" : "cmp_sens", "ok", { d: Math.abs(round(ds * 10) / 10), who: ds > 0 ? 0 : 1, x: round(Math.pow(10, Math.abs(ds) / 10) * 10) / 10 })); }
  if (t === "speaker" && known(a, "sens") && known(b, "sens") && cond(a, "sens") !== cond(b, "sens")) notes.push(f("cmp_sens_method", "cond", { a: cond(a, "sens"), b: cond(b, "sens") }));
  if ((t === "speaker" || t === "sub") && known(a, "fr") && known(b, "fr")) {
    var bc = bassCmp(a, b);
    notes.push(bc.r === "unclear" ? f("cmp_fr_method", "cond", { a: bc.ca, b: bc.cb }) : bc.r === "equal" ? f(t === "sub" ? "cmp_fr_subs" : "cmp_fr_same", "ok", {}) : /likely/.test(bc.r) ? f("cmp_fr_likely", "cond", { who: bc.r === "likely_lower" ? 1 : 0, a: Math.min(bc.a, bc.b), b: Math.max(bc.a, bc.b) }) : f(t === "sub" ? "cmp_fr_sub" : "cmp_fr", "ok", { who: bc.r === "higher" ? 0 : 1, a: Math.min(bc.a, bc.b), b: Math.max(bc.a, bc.b) }));
  }
  if ((t === "amp" || t === "avr") && ampPower(a) && ampPower(b)) {
    var pa = ampPower(a), pb = ampPower(b), db = 10 * log10(pa.w / pb.w);
    notes.push(f(Math.abs(db) < 1.5 ? "cmp_w_same" : "cmp_w", "ok", { db: Math.abs(round(db * 10) / 10), who: db > 0 ? 0 : 1 })); if (pa.c !== pb.c) notes.push(f("cmp_w_method", "cond", { a: pa.c, b: pb.c }));
  }
  if (t === "avr") { var x = val(a, "amps"), y = val(b, "amps"); if (x && y && x !== y) notes.push(f("cmp_ch", "ok", { who: x > y ? 0 : 1, a: x, b: y })); }
  if (t === "sub") {
    if (known(a, "box") && known(b, "box") && val(a, "box") !== val(b, "box")) notes.push(f("cmp_box", "ok", { who: val(a, "box") === "ported" ? 0 : 1 })); var ra = val(a, "rms"), rb = val(b, "rms"); if (ra && rb && Math.max(ra, rb) / Math.min(ra, rb) >= 1.3) notes.push(f("cmp_rms", "ok", { more: ra > rb ? 0 : 1, a: Math.max(ra, rb), b: Math.min(ra, rb) }));
    var la = bassWay(a), lb = bassWay(b); if (la && lb && la.tol && la.tol === lb.tol && la.room === lb.room && Math.min(la.hz, lb.hz) < 20 && Math.abs(la.hz - lb.hz) >= 2) { notes = notes.filter(function (z) { return z.code !== "cmp_fr_subs"; }); if (!notes.some(function (z) { return z.code === "cmp_fr_sub"; })) notes.push(f("cmp_infra", "ok", { who: la.hz < lb.hz ? 0 : 1, a: Math.min(la.hz, lb.hz), b: Math.max(la.hz, lb.hz) })); }
  }
  if ((t === "speaker" || t === "sub") && known(a, "dim") && known(b, "dim")) { var va = vol3(a), vb = vol3(b); if (Math.max(va, vb) / Math.min(va, vb) >= 1.3) notes.push(f("cmp_size", "ok", { small: va < vb ? 0 : 1, a: round(Math.min(va, vb)), b: round(Math.max(va, vb)) })); }
  if (t === "speaker") { var ld = function (p) { return Math.min(val(p, "zmin") ? val(p, "zmin") / DIP : 99, val(p, "znom") || 99); }, za = ld(a), zb = ld(b); if (za < 99 && zb < 99 && (za < 5.5) !== (zb < 5.5)) notes.push(f("cmp_load", "ok", { hard: za < zb ? 0 : 1, a: val(za < zb ? a : b, "zmin") || val(za < zb ? a : b, "znom") })); }
  var missing = []; rows.forEach(function (r) { r.v.forEach(function (z, i) { if (!z) missing.push({ i: i, k: r.k }); }); });
  var pr = items.map(function (p) { return price(p, q.cur, q.own, q.fx, q.country); }), gap = null;
  if (pr[0].v != null && pr[1].v != null) {
    var diff = Math.abs(pr[0].v - pr[1].v), hi = pr[0].v > pr[1].v ? 0 : 1, gains = notes.filter(function (n) { return n.data.who === hi && !/method/.test(n.code); }).length;
    gap = { v: diff, hi: hi, pct: round(diff / Math.min(pr[0].v, pr[1].v) * 100), gains: gains, miss: missing.length, code: diff / Math.min(pr[0].v, pr[1].v) < .1 ? "gap_small" : gains ? "gap_some" : "gap_open" };      // partial data never says that a gap is unjustified: it says that it does not explain it
  }
  return { same: true, rows: rows, notes: notes, missing: missing, prices: pr, gap: gap };
}

/* ---- fix: one reversible change at a time ---- */
var FIX = {
  speech: ["speech_mode", "stereo_pcm", "virtual_off", "angle_ear", "center_up", "night"],
  bass: ["sub_down", "port_wall", "seat_forward", "sub_move", "phase", "cross_80"],
  place: ["toe", "triangle", "wall_gap", "rear_side", "distance_set"],
  lr: ["swap_cables", "balance_zero", "swap_speakers", "mono_test"],
  sync: ["lip_zero", "lip_step", "pass_through", "wired", "other_app"],
  tired: ["volume_down", "eq_flat", "toe_out", "soft_first", "loudness_off"],
  hum: ["hum_inputs", "hum_one", "hum_ground", "hum_sub", "hum_cable", "hum_socket"],
  distort: ["dis_level", "dis_other", "dis_digital", "dis_bass", "dis_side", "dis_sub"],
  drops: ["drop_source", "drop_hdmi", "drop_pcm", "drop_net", "drop_bt", "drop_sleep"],
  protect: ["pro_cool", "pro_strands", "pro_bare", "pro_one", "pro_load"]
};
var NEEDS = { sub_down: "sub", sub_move: "sub", phase: "sub", cross_80: "sub", center_up: "center", distance_set: "avr", rear_side: "surr", port_wall: "spk", hum_ground: "tt", hum_sub: "sub", hum_cable: "line", dis_side: "wired", dis_sub: "sub", dis_digital: "digital", drop_hdmi: "tvbox", drop_pcm: "tvbox", drop_net: "netbox", drop_bt: "phonebox", pro_strands: "wired", pro_bare: "wired", pro_one: "wired", pro_load: "wired", swap_cables: "spk", swap_speakers: "spk", balance_zero: "spk", toe: "spk", toe_out: "spk", triangle: "spk", wall_gap: "spk" };
function fits(step, rig) {                          // with a described system: only steps that system can do
  if (!rig || !rig.items || !rig.items.length) return true; var n = NEEDS[step]; if (rig.asm && /^(sub|center|surr)$/.test(n)) return true; if (step === "stereo_pcm") return !count(rig, "center"); if (!n) return true; if (n === "wired") return count(rig, "front") > 0 && !count(rig, "active") && count(rig, "amp") + count(rig, "avr") + count(rig, "power") > 0; if (n === "line") return count(rig, "amp") + count(rig, "avr") + count(rig, "pre") + count(rig, "active") > 0; if (n === "digital") return count(rig, "streamer") + count(rig, "dac") > 0 || (rig.srcs || []).length > 0; if (n === "tvbox") return count(rig, "tv") > 0 || count(rig, "avr") + count(rig, "bar") > 0; if (n === "netbox") return count(rig, "streamer") > 0 || (rig.srcs || []).indexOf("builtin") > -1 || (rig.items || []).some(function (i) { return has(i.p, "inputs", "net"); }); if (n === "phonebox") return (rig.srcs || []).indexOf("phone") > -1 || (rig.items || []).some(function (i) { return has(i.p, "inputs", "bt"); });
  if (n === "spk") return count(rig, "front") > 0 || count(rig, "active") > 0; if (n === "avr") return count(rig, "avr") + count(rig, "proc") > 0; return count(rig, n) > 0;
}
function fix(kind, results, rig) {                       // results: {step: 'better'|'same'|'worse'|'skip'}
  var s = (FIX[kind] || []).filter(function (z) { return fits(z, rig); }), i, r = results || {}, done = [];
  for (i = 0; i < s.length; i++) { if (r[s[i]] === "better") return { solved: s[i], step: null, done: done.concat(s[i]), left: s.length - i - 1 }; if (!r[s[i]]) return { step: s[i], n: i + 1, of: s.length, done: done, left: s.length - i }; done.push(s[i]); }
  return { step: null, over: true, done: done, left: 0 };
}
/* A model that is not in the catalog: the visitor types what is printed on it. */
function custom(type, d) {
  var p = { id: "x-" + type, brand: "", model: d.name || "", type: type, custom: true, src: [], f: {} };
  if (type === "speaker") p.role = d.role || "bookshelf";
  if (d.sens > 0) p.f.sens = { v: +d.sens, c: "typed by you" }; if (d.z > 0) p.f.znom = { v: +d.z, c: "typed by you" }; if (d.zm > 0 && !(d.z > 0 && +d.zm > +d.z)) p.f.zmin = { v: +d.zm, c: "typed by you" };      // the lowest point: the printed value hides it (1.1.2027)
  if (d.w > 0) p.f[type === "avr" || type === "amp" ? "w8" : "rms"] = { v: +d.w, c: "typed by you" };
  if (d.inputs && d.inputs.length) p.f.inputs = { v: d.inputs }; return p;
}
return { matchBox: matchBox, ampFor: ampFor, fitRig: fitRig, loadCheck: loadCheck, lowestLoad: lowestLoad, multi: multi, sure: sure, shares: shares, specOf: specOf, sockOf: sockOf, noPower: noPower, full: full, subsRel: subsRel, leader: leader, bassCmp: bassCmp, bassWay: bassWay, partsWhy: partsWhy, partsCon: partsCon, losses: losses, proven: proven, ROLES: ROLES, EARS: EARS, KINDS: KINDS, SETUPS: SETUPS, rolesOf: rolesOf, count: count, rigName: rigName, first: first, allOf: allOf, subsCheck: subsCheck, rigCheck: rigCheck, advise: advise, offers: offers, ASKS: ASKS, AREAS: AREAS, build: build, evaluate: evaluate, tweak: tweak, acts: acts, ACTS: ACTS, diff: diff, metrics: metrics, weights: weights, TRACKS: TRACKS, COMPS: COMPS, tasteUsed: tasteUsed, pool: pool, calRank: calRank, upgrade: upgrade, check: check, compare: compare, fix: fix, FIX: FIX, drive: drive, level: level, sensRange: sensRange, place: place, avrLayout: avrLayout, hybrid: hybrid, subTo: subTo, tvTo: tvTo, ttTo: ttTo, playerTo: playerTo, projTo: projTo, srcTo: srcTo, cartTo: cartTo, headTo: headTo, line: line, rate: rate, crossover: crossover, price: price, total: total, mains: mains, plugOk: plugOk, grid: grid, GRID: GRID, home: home, subFit: subFit, loss: loss, confidence: confidence, unknowns: unknowns, growth: growth, future: future, roomTips: roomTips, WANT: WANT, custom: custom, LAYOUTS: LAYOUTS, GOALS: GOALS, NEED: NEED, val: val, has: has, worst: worst, needs: needs };
});
;self.GearV=self.GearV||{};self.GearV["engine.js"]="201d4aa5";
