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
function f(code, level, data, src) { return { code: code, level: level, data: data || {}, src: src || null }; }
function worst(a) { return a.reduce(function (w, x) { return ORDER[x.level] > ORDER[w] ? x.level : w; }, "ok"); }
function src(p, k) { var i = p && p.f && p.f[k] ? p.f[k].s || 0 : 0; return p && p.src && p.src[i] ? p.src[i] : null; }
function log10(x) { return Math.log(x) / Math.LN10; }
function round(x) { return Math.round(x); }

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
    else if (/1 W \/ 1 m at 4 ohm/.test(c)) a = b = 0;                               // maker's note equals 2.83 V into 4 ohm in its own table
    else if (/in-room/.test(c)) a = -4;                                                    // a room adds level: the free-field figure is lower
    else if (/impedance not stated|voltage not stated|condition not/.test(c)) { vague = true; b = 0; a = -1.5; }
    lo = Math.min(lo, v + a); hi = Math.max(hi, v + b);
  });
  return { lo: lo, hi: hi, vague: vague, conflict: all.length > 1, values: all };
}
function level(sp, watts8, dist) {
  var s = sensRange(sp); if (!s || !watts8 || !dist) return null;
  var g = 10 * log10(watts8 * 8 / (2.83 * 2.83)), d = Math.log(Math.max(dist, 1)) / Math.LN2;
  return { lo: s.lo + g + 3 - 6 * d, hi: s.hi + g + 3 - 3 * d, sens: s, watts: watts8, dist: dist };
}
function ampPower(a) {                              // 8 ohm watts and how good that number is
  var w = val(a, "w8"); if (w) return { w: w, c: cond(a, "w8"), k: "w8" };
  var w6 = val(a, "w6"); if (w6) return { w: w6 * 6 / 8, c: cond(a, "w6"), k: "w6", est: true };
  return null;
}
function noPower(a) { return a && (a.kind === "pre" || a.kind === "proc"); }
function drive(a, sp, dist, loud) {
  if (noPower(a)) return { verdict: "need", findings: [f("needs_power_amp", "need", {}, a.src && a.src[0])], level: null };
  var out = [], z = val(sp, "znom"), zm = val(sp, "zmin"), p = ampPower(a), need = NEED[loud || "mid"], d = dist || 3, L;
  var low = z && z <= 4 || zm && zm < 3.6 || !z && zm && zm < 4.8 && !(sp.f && sp.f.compat);   // no nominal value: a 6 ohm speaker may dip to 4.8 (80%)
  if (low) {
    if (known(a, "w4")) out.push(f("z_low_ok", "ok", { z: z, zm: zm, w4: val(a, "w4") }, src(a, "w4")));
    else if (val(a, "minload") && val(a, "minload") <= (z && zm ? Math.min(z, zm) : z || zm)) out.push(f("z_low_min", "ok", { z: z, zm: zm, m: val(a, "minload") }, src(a, "minload")));
    else out.push(f("z_low_unk", "cond", { z: z, zm: zm }, src(sp, zm ? "zmin" : "znom")));
  } else if (!z && !zm && !(sp.f && sp.f.compat)) out.push(f("z_unk", "unk", {}));
  if (!p) out.push(f("w_unk", "unk", {}));
  else if (!known(sp, "sens")) out.push(f("sens_unk", "unk", { w: p.w }));
  else {
    L = level(sp, p.w, d); if (!dist) L.assumed = true;
    var data = { lo: round(L.lo), hi: round(L.hi), need: need, w: round(p.w), dist: d, assumed: !dist, slo: round(L.sens.lo * 10) / 10, shi: round(L.sens.hi * 10) / 10, est: !!p.est };
    if (/ONE channel|headline|condition not/.test(p.c)) data.weak = true;
    out.push(f(L.lo >= need ? "level_ok" : L.hi >= need ? "level_edge" : "level_short", L.lo >= need ? "ok" : "cond", data, src(sp, "sens")));
    if (L.sens.conflict) out.push(f("sens_conflict", L.lo >= need === L.hi >= need ? "ok" : "cond", { values: L.sens.values.map(function (x) { return x.v; }), notes: L.sens.values.map(function (x) { return x.c; }) }, src(sp, "sens")));
  }
  var r = val(sp, "ampw");
  if (r && p && p.w > r[1]) out.push(f("w_over", "cond", { w: round(p.w), max: r[1] }, src(sp, "ampw")));
  else if (r && p && p.w < r[0]) out.push(f("w_under", "cond", { w: round(p.w), min: r[0] }, src(sp, "ampw")));
  return { verdict: worst(out), findings: out, level: L || null };
}

/* ---- connections, always from an output to an input ---- */
function generic(type, spec) { return { id: "", brand: "", model: "", type: type, f: spec || {}, src: [], generic: true }; }
var SOUND = { soundbar: 1, active: 1, avr: 1, amp: 1, streamer: 1, dac: 1 };
function powerOnly(dst) { return dst.kind === "power" ? { verdict: "need", findings: [f("need_preamp", "need", {}, src(dst, "inputs"))], cable: "need_preamp" } : null; }
function headOut(p) { var o = val(p, "outputs"); return !o ? null : o.some(function (x) { return /^(headphone|hp\d+)$/.test(x); }); }
function tvTo(tv, dst) {
  if (powerOnly(dst)) return powerOnly(dst);
  var o = val(tv, "outputs") || [], i = val(dst, "inputs") || [], out = [], unk = !known(tv, "outputs");
  var tvArc = o.indexOf("earc") > -1 ? "eARC" : o.indexOf("arc") > -1 ? "ARC" : "", dArc = i.indexOf("earc") > -1 ? "eARC" : i.indexOf("arc") > -1 ? "ARC" : "";
  var tvOpt = o.indexOf("optical") > -1, dOpt = i.indexOf("optical") > -1 || i.indexOf("optical_adapter") > -1;
  if (dArc && tvArc) out.push(f(dArc === "eARC" && tvArc === "eARC" ? "tv_earc" : "tv_arc", "ok", {}, src(dst, "inputs")));
  else if (dOpt && tvOpt) out.push(f(i.indexOf("optical") > -1 ? "tv_opt" : "tv_opt_adapter", "ok", {}, src(dst, "inputs")));
  else if (unk && (dArc || dOpt)) out.push(f("tv_check", "cond", { arc: dArc, opt: dOpt }, src(dst, "inputs")));
  else if (!dArc && !dOpt && known(dst, "inputs") && (i.indexOf("line") > -1 || i.indexOf("aux") > -1)) out.push(f("tv_need_dac", "need", { opt: tvOpt, unk: unk }, src(dst, "inputs")));
  else if (tvArc && !dArc && dOpt && !tvOpt) out.push(f("tv_no_optical", "need", {}, src(tv, "outputs")));
  else if (dArc && !tvArc && tvOpt && !dOpt) out.push(f("tv_no_arc", "need", {}, src(dst, "inputs")));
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
  else if (i.indexOf("line") > -1) x = f("tv_need_dac", "need", {}, src(dst, "inputs"));
  else x = f("inputs_unk", "unk", {});
  return { verdict: x.level, findings: [x], cable: x.code };
}
function projTo(pj, dst) { var x = powerOnly(dst) ? f("need_preamp", "need", {}) : dst.type === "avr" ? f("pj_avr", "ok", {}) : f("pj_other", "cond", {}); return { verdict: x.level, findings: [x], cable: x.code }; }
/* Streamer, DAC or phono stage into the box: an analogue pair, or a digital cable both ends share. */
function srcTo(s, dst) {
  if (powerOnly(dst)) return powerOnly(dst);
  var o = val(s, "outputs"), i = val(dst, "inputs"), x, d = o && i ? ["usb", "optical", "coax"].filter(function (k) { return o.indexOf(k) > -1 && i.indexOf(k) > -1; })[0] : null, an = o && (o.indexOf("line") > -1 || o.indexOf("xlr") > -1);
  var li = i && (i.indexOf("line") > -1 || i.indexOf("aux") > -1), xl = o && i && o.indexOf("xlr") > -1 && i.indexOf("xlr") > -1;
  if (!o || !i) x = f("inputs_unk", "unk", {});
  else if (an && (li || xl)) x = f(xl && !li ? "xlr_ok" : "line_ok", "ok", {}, src(dst, "inputs"));
  else if (d) x = f("dig_ok", "ok", { k: d }, src(s, "outputs"));
  else if (!an && li) x = f("dig_need_dac", "need", {}, src(s, "outputs"));
  else x = f("line_none", "no", {}, src(dst, "inputs"));
  return { verdict: x.level, findings: [x], cable: x.code };
}
function cartTo(c, dst) {                           // cartridge type against the phono input that is there
  var i = val(dst, "inputs") || [], mm = i.indexOf("phono") > -1 || i.indexOf("phono_mm") > -1, mc = i.indexOf("phono_mc") > -1, d = val(c, "design");
  if (!mm && !mc || !d) return null;
  return d === "MC" ? mc ? f("cart_mc_ok", "ok", {}, src(dst, "inputs")) : f("cart_mc", "need", {}, src(dst, "inputs")) : mm ? f("cart_mm_ok", "ok", {}, src(dst, "inputs")) : f("cart_mm_no", "need", {}, src(dst, "inputs"));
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
  else if (known(dst, "inputs") && (i.indexOf("line") > -1 || i.indexOf("aux") > -1)) out.push(f("tt_need_pre", "need", {}, src(dst, "inputs")));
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
function subTo(box, sub) {
  var out = [], i = val(sub, "inputs");
  if (box.type === "avr") {
    var n = val(box, "subs"); out.push(n ? f("sub_lfe", "ok", { n: n }, src(box, "subs")) : f("sub_lfe_unk", "cond", {}));
  } else if (box.type === "amp") {
    if (has(box, "outputs", "sub")) out.push(f("sub_out", "ok", {}, src(box, "outputs")));
    else if (has(box, "outputs", "pre")) out.push(f("sub_pre", "cond", {}, src(box, "outputs")));
    else if (i && i.indexOf("speaker") > -1) out.push(f("sub_high", "cond", {}, src(sub, "inputs")));
    else out.push(f(known(box, "outputs") ? "sub_no_out" : "sub_unk", known(box, "outputs") ? "need" : "unk", {}, src(box, "outputs")));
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
function layout(id) { return LAYOUTS.filter(function (l) { return l.id === id; })[0]; }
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
function price(p, cur, own, fx) {                   // {v, kind:'local'|'shop'|'est'|'none'}: the buyer's own market first, then another country's price, converted and marked
  if (own && own[p.id] > 0) return { v: own[p.id], kind: "local" };
  var pair = p.type === "speaker" || p.type === "active", k = MONEY[cur] || MONEY.USD, ref = null;
  for (var n = 0; n < k.length; n++) {
    var x = p.f[k[n]]; if (!x) continue; var unit = 1;
    if (pair) { if (x.c === "each") unit = needs(p); else if (x.c !== "pair") { ref = ref || x; continue; } }
    var est = x.u !== cur, a = rate(fx, cur), b = rate(fx, x.u); if (est && !(a > 0 && b > 0)) continue;
    return { v: x.v * unit * (est ? a / b : 1), kind: est ? "est" : "shop", m: x.m, d: (p.src[x.s || 0] || p.src[0]).d, was: x.u };
  }
  return ref ? { v: null, kind: "none", why: "unit", ref: ref.v, u: ref.u } : { v: null, kind: "none" };
}
function needs(p) { return p.role === "center" || p.one ? 1 : 2; }
function total(parts, cur, own, fx) {
  var t = 0, miss = [], est = false;
  parts.forEach(function (p) { var x = price(p, cur, own, fx); if (x.v == null) miss.push(p); else { t += x.v; if (x.kind === "est") est = true; } });
  return { v: t, miss: miss, est: est };
}

/* ---- build: up to three systems that differ in kind ---- */
var GOALS = ["speech", "movies", "music", "both", "simple"];
function usable(c) { return c.items.filter(function (p) { return p.status !== "quarantine"; }); }
function build(c, q) {                              // q {goal,use,budget,cur,dist,loud,sofa,sides,ceil,nb,open,own,fx,sub}
  var must = q.must || null, all = usable(c), loud = q.loud || "mid", cand = [], big = q.open === "yes" || q.dist > 4;
  function by(t, r) { return all.filter(function (p) { return p.type === t && (!p.old || p === must) && !p.kind && (!r || p.role === r); }); }
  if (must && price(must, q.cur, q.own, q.fx).v == null) return { picks: [], tried: 0, needPrice: must, cheapest: null, place: place(q) };   // unknown total: never "within budget"
  var P = {}; function cost(p) { if (!(p.id in P)) { var x = price(p, q.cur, q.own, q.fx); P[p.id] = x.v == null ? null : x.v; } return P[p.id]; }
  function can(a, b) { var x = cost(a), y = cost(b); return x != null && y != null && !(q.budget && x + y > q.budget); }
  function push(kind, parts, score, notes, lay) {
    if (must && parts.indexOf(must) < 0) return;
    var t = total(parts, q.cur, q.own, q.fx); if (t.miss.length) return;                    // a package with an unpriced part is never "in budget"
    if (q.budget && t.v > q.budget) return;
    var fit = q.budget ? Math.min(t.v / q.budget, 1) : 0.5;                                // among equals, use the budget; it never lifts a worse fit
    cand.push({ kind: kind, parts: parts, total: t.v, est: t.est, score: score * 100 + fit * 30 - (t.est ? 12 : 0), notes: notes || [], layout: lay });
  }
  var W = { speech: { bar: 3, act: 2, st: 1, th: 3 }, movies: { bar: 2, act: 1, st: 1, th: 4 }, music: { bar: 0, act: 3, st: 4, th: 1 }, both: { bar: 1, act: 3, st: 3, th: 4 }, simple: { bar: 4, act: 3, st: 1, th: 0 } }[q.goal || "both"];
  var small = q.sides === "none", noSub = q.nb === "yes";
  by("soundbar").forEach(function (b) {
    var s = W.bar, ch = val(b, "channels") || "", hs = /\.4|\.2$/.test(ch); if (!known(b, "channels")) s -= .4;
    if (q.goal === "movies" && val(b, "sub")) s += .3; if (noSub && val(b, "sub")) s -= .3; if (q.goal === "speech" && parseInt(ch, 10) >= 3) s += .6; if (q.goal === "movies" && hs) s += .3;
    push("bar", [b], s, [], ch);
  });
  by("active").forEach(function (a) { push("act", [a], W.act + (has(a, "inputs", "arc") || has(a, "inputs", "earc") ? .3 : -1), ["act_sub_later"], "2.0"); });
  var amps = by("amp").concat(by("avr").filter(function (a) { return q.goal !== "music"; })), books = by("speaker", "bookshelf"), towers = by("speaker", "tower"), subs = by("sub"), cens = by("speaker", "center");
  function tvReady(a) { return has(a, "inputs", "arc") || has(a, "inputs", "earc") || has(a, "inputs", "optical"); }
  amps.forEach(function (a) {
    var isAvr = a.type === "avr"; if (isAvr) return;
    books.concat(towers).forEach(function (s) {
      if (!can(a, s) || must && a !== must && s !== must) return;
      var d = drive(a, s, q.dist, loud); if (d.verdict === "no") return;
      var sc = W.st - (ampPower(a) ? 0 : .2) + (d.verdict === "ok" ? .5 : d.verdict === "cond" ? .1 : -.8) + (q.use !== "music" && q.goal !== "music" ? (tvReady(a) ? .3 : -1.2) : 0);
      if (big && s.role === "tower") sc += .3; if (small && s.role === "tower") sc -= .4;
      push("st", [a, s], sc, d.findings, "2.0");
    });
  });
  // theatre: receiver + front pair + centre of the same maker line, then surrounds and a sub when they fit
  by("avr").forEach(function (a) {
    if (!ampPower(a)) return;
    books.concat(big || must && must.role === "tower" ? towers : []).forEach(function (s) {
      if (!can(a, s) || must && must.role !== "center" && must.type !== "sub" && a !== must && s !== must) return;
      var ce = cens.filter(function (x) { return x.brand === s.brand && line(x) === line(s); })[0]; if (!ce) return;
      var d = drive(a, s, q.dist, loud), sc = W.th + (d.verdict === "ok" ? .5 : d.verdict === "cond" ? .1 : -.8), base = [a, s, ce];
      var sb = subs.filter(function (x) { return x.brand === s.brand && price(x, q.cur, q.own, q.fx).v != null; }).sort(function (x, y) { return price(x, q.cur, q.own, q.fx).v - price(y, q.cur, q.own, q.fx).v; });
      var sides = q.sides !== "none" && avrLayout(a, "5.1").verdict === "ok", su = books.filter(function (x) { return x.brand === s.brand && line(x) === line(s); })[0] || by("speaker", "surround").filter(function (x) { return x.brand === s.brand; })[0];
      push("th", base, sc - .5, d.findings, "3.0");
      if (must && must.type === "sub") sb = [must];
      sb.slice(0, 3).forEach(function (w) {
        push("th", base.concat(noSub ? [] : [w]), sc + (noSub ? -.5 : .2), d.findings, noSub ? "3.0" : "3.1");
        if (sides && su) push("th", base.concat([su], noSub ? [] : [w]), sc + (q.sides === "both" ? .7 : .1) - (q.sofa === "wall" ? .1 : 0) - (q.sides ? 0 : .3), d.findings, noSub ? "5.0" : "5.1");
      });
    });
  });
  cand.sort(function (x, y) { return y.score - x.score || x.total - y.total || (ids(x) < ids(y) ? -1 : 1); });
  var out = [], seen = {}, brand = {};
  cand.forEach(function (x) { if (out.length < 3 && !seen[x.kind] && x.score >= 100) { seen[x.kind] = 1; brand[x.parts[x.parts.length > 1 ? 1 : 0].brand] = 1; out.push(x); } });
  if (!out.length && must && cand.length) { out.push(cand[0]); brand[cand[0].parts[cand[0].parts.length > 1 ? 1 : 0].brand] = 1; }   // the visitor's own choice is shown even when we would not start there
  if (out.length) cand.forEach(function (x) {                                             // fill up with another maker of an already shown kind
    var b = x.parts[x.parts.length > 1 ? 1 : 0].brand; if (out.length < 3 && out.indexOf(x) < 0 && !brand[b] && x.score >= out[0].score - 120) { brand[b] = 1; out.push(x); }
  });
  if (out.length < 2) cand.forEach(function (x) { if (out.length < 2 && out.indexOf(x) < 0 && out.length && x.score >= out[0].score - 120 && x.parts[0].id !== out[0].parts[0].id) out.push(x); });
  // someone who can spend 2,000 should also see what a much cheaper system does: the best one at 60% of the budget or less
  if (q.budget && out.length && !out.some(function (x) { return x.total <= q.budget * .6; })) {
    var sv = cand.filter(function (x) { return x.total <= q.budget * .6 && x.score >= 100; })[0]; if (sv) { sv.saver = true; if (out.length > 2) out.pop(); out.push(sv); }
  }
  return { picks: out, tried: cand.length, cheapest: cheapest(all, q), place: place(q) };
}
function ids(x) { return x.parts.map(function (p) { return p.id; }).join("+"); }
/* Series name, so that a centre or surround is only matched with its own family. */
var SERIES = [/^(Prime|Ultra Evolution|Ultra|Reserve|Signature Elite|Monitor XT|Stage|Studio|LS50|Debut 3\.0|Debut Reference 3\.0|Debut Reference|Debut 2\.0|Uni-Fi 2\.0|Bronze|Silver|Gold|Platinum|Diamond 12|Evo5|Rubikore|Emit|Evoke|Contour|Confidence|Aria Evo X|Theva|Kanta|Sopra|Lumina|Sonetto|Borea|Solstice|Magellan|Motion XT|Motion|Founder|Persona|Premier|Prestige|Concert Element|C 60|1961|1723|1610|1528|Opticon|Solano 2\.0|Vela 2\.0|Signature|Monitor S|Response|twenty5|Prodigy|Concept|RP-\d|R-\d|LX-|30\d\dc|50\d\d|F30\d|F50\dE|F5E|F55E|AE30|AE50|AE10|Spirit|Cinema M|Radia R|Reference|Aura|Q|R).*$/];
var FAMILY = [[/^(60\d|HTM6) S3/, "600 S3"], [/^(70\d|HTM7\d) S3/, "700 S3"], [/^80\d D4/, "800 D4"], [/^(A\d\.2|AC\d)/, "A-Line"], [/^(D\d\.2|DC1|DS1)/, "D-Line"], [/^(SCM|C[13]C)/, "ATC"], [/^RP-/, "RP"], [/^R-/, "R-"], [/^30\d\dc/, "3000"], [/^50\d\d$/, "5000"], [/^F30\d/, "F300"], [/^F(50\dE|5E|55E)/, "F500E"]];
function line(p) { for (var i = 0; i < FAMILY.length; i++) if (FAMILY[i][0].test(p.model)) return p.brand + FAMILY[i][1]; return p.model.replace(SERIES[0], "$1").replace(/ Meta$/, ""); }
function cheapest(all, q) {
  var m = null; all.forEach(function (p) { if (p.type !== "soundbar" || p.old) return; var x = price(p, q.cur, q.own, q.fx); if (x.v != null && (!m || x.v < m.v)) m = { p: p, v: x.v }; }); return m;
}

/* ---- upgrade: keep / try free / weakest link / next step ---- */
function upgrade(q) {                               // q {goal, items:[products], dist, loud, room..., tried:bool}
  var g = {}, keep = [], free = [], limits = [], next = null; q.items.forEach(function (p) { (g[p.type] = g[p.type] || []).push(p); });
  var a = (g.amp || [])[0], r = (g.avr || [])[0], s = (g.speaker || []).filter(function (x) { return x.role !== "center" && x.role !== "height"; })[0] || (g.speaker || [])[0], c = (g.speaker || []).filter(function (x) { return x.role === "center"; })[0], sub = g.sub || [], b = (g.soundbar || [])[0], act = (g.active || [])[0], box = a || r, cal = !!r || !!(a && known(a, "eq")), tools = (g.calib || []).map(function (x) { return val(x, "use"); });
  var d = box && s ? drive(box, s, q.dist, q.loud) : null;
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
    free = ["fr_closer", cal ? "fr_calib" : "fr_triangle"]; next = shortP ? "nx_sens" : d && d.findings.some(function (x) { return x.code === "level_ok"; }) ? "nx_none_power" : box && s && !ampPower(box) ? "nx_unknown_power" : d && d.findings.some(function (x) { return x.code === "level_edge"; }) ? "nx_sens" : "nx_unknown";
  } else if (q.goal === "surround") {
    free = r ? ["fr_calib", "fr_upmix"] : ["fr_triangle", "fr_closer"]; var p5 = place(q).filter(function (x) { return x.id === "5.1"; })[0];
    if (p5.level === "no") next = "nx_no_place"; else if (!r) next = "nx_avr"; else next = avrLayout(r, "5.1").verdict === "ok" ? "nx_surrounds" : "nx_unknown";
  } else {                                          // clarity / stereo image / just better
    free = cal ? ["fr_triangle", "fr_wall", "fr_calib"] : ["fr_triangle", "fr_wall"]; next = shortP ? "nx_sens" : box && s ? "nx_none_room" : b ? "nx_stereo" : "nx_unknown";
  }
  q.items.forEach(function (p) {
    var bad = shortP && p === box ? "kp_maybe" : p.type === "sub" && q.nb === "yes" ? "kp_quiet" : p.old ? "kp_old" : "kp_yes"; keep.push({ p: p, code: bad });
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
    var i = val(bx, "inputs"), c = bx.kind === "power" ? f("need_preamp", "need", {}) : !i ? f("inputs_unk", "unk", {}) : has(bx, "inputs", "usb") ? f("pc_usb", "ok", {}, src(bx, "inputs")) : has(bx, "inputs", "bt") && q.source === "phone" ? f("ph_bt", "ok", {}, src(bx, "inputs")) : has(bx, "inputs", "net") && q.source === "phone" ? f("ph_net", "ok", {}, src(bx, "inputs")) : f("pc_need_dac", "need", {}, src(bx, "inputs"));
    steps.push({ a: s, b: bx, r: { verdict: c.level, findings: [c] }, k: "pc" });
  }
  if (bx && q.source === "line") steps.push({ a: s, b: bx, k: "line", r: q.src ? srcTo(q.src, bx) : powerOnly(bx) || (function () { var ok = has(bx, "inputs", "line") || has(bx, "inputs", "aux"); var x = ok ? f("line_ok", "ok", {}, src(bx, "inputs")) : known(bx, "inputs") ? f("line_none", "no", {}, src(bx, "inputs")) : f("inputs_unk", "unk", {}); return { verdict: x.level, findings: [x] }; })() });
  if (q.amp2 && bx && bx.type === "avr") steps.push({ a: bx, b: q.amp2, r: hybrid(bx, q.amp2), k: "hybrid" });
  var feed = q.amp2 || bx;
  if (feed && q.spk) { var t = spkTo(feed, q.spk); steps.push({ a: feed, b: q.spk, r: t || drive(feed, q.spk, q.dist, q.loud), k: "spk" }); }
  (q.subs || (q.sub ? [q.sub] : [])).forEach(function (w) { if (bx) steps.push({ a: bx, b: w, r: subTo(bx, w), k: "sub" }); });
  var v = steps.length ? worst(steps.map(function (x) { return { level: x.r.verdict }; })) : "unk";
  return { verdict: v, steps: steps, cross: q.spk && (q.sub || q.subs && q.subs.length) ? crossover(q.spk) : null };
}

/* ---- compare ---- */
function compare(items, q) {
  var t = items[0] && items[0].type, same = items.every(function (p) { return p.type === t; }), notes = [], rows = [];
  if (!same) return { same: false, rows: [], notes: [f("cmp_types", "no", {})], gap: null };
  var keys = { speaker: ["sens", "znom", "zmin", "fr", "ampw"], sub: ["fr", "rms", "peak", "inputs"], amp: ["w8", "w4", "wmax", "minload", "ch", "inputs", "outputs"], headphone: ["znom"], cartridge: ["design"], projector: ["outputs"], player: ["outputs"], calib: ["use"], avr: ["amps", "proc", "w8", "eq", "pre", "subs", "inputs"], soundbar: ["channels", "inputs", "sub"], active: ["inputs", "fr"], dac: ["inputs", "outputs"], streamer: ["inputs", "outputs"], phono: ["inputs", "outputs"], tv: ["outputs"], turntable: ["outputs"] }[t];
  keys.forEach(function (k) { rows.push({ k: k, v: items.map(function (p) { return p.f[k] || null; }) }); });
  var a = items[0], b = items[1];
  if (t === "speaker" && known(a, "sens") && known(b, "sens")) { var ds = val(a, "sens") - val(b, "sens"); notes.push(f(Math.abs(ds) < 1.5 ? "cmp_sens_same" : "cmp_sens", "ok", { d: Math.abs(round(ds * 10) / 10), who: ds > 0 ? 0 : 1, x: round(Math.pow(10, Math.abs(ds) / 10) * 10) / 10 })); }
  if (t === "speaker" && known(a, "sens") && known(b, "sens") && cond(a, "sens") !== cond(b, "sens")) notes.push(f("cmp_sens_method", "cond", { a: cond(a, "sens"), b: cond(b, "sens") }));
  if ((t === "speaker" || t === "sub") && known(a, "fr") && known(b, "fr")) {
    var ca = cond(a, "fr"), cb = cond(b, "fr"), l = val(a, "fr")[0] - val(b, "fr")[0];
    notes.push(ca !== cb ? f("cmp_fr_method", "cond", { a: ca, b: cb }) : Math.abs(l) < 4 ? f("cmp_fr_same", "ok", {}) : f("cmp_fr", "ok", { who: l < 0 ? 0 : 1, a: val(a, "fr")[0], b: val(b, "fr")[0] }));
  }
  if ((t === "amp" || t === "avr") && ampPower(a) && ampPower(b)) {
    var pa = ampPower(a), pb = ampPower(b), db = 10 * log10(pa.w / pb.w);
    notes.push(f(Math.abs(db) < 1.5 ? "cmp_w_same" : "cmp_w", "ok", { db: Math.abs(round(db * 10) / 10), who: db > 0 ? 0 : 1 })); if (pa.c !== pb.c) notes.push(f("cmp_w_method", "cond", { a: pa.c, b: pb.c }));
  }
  if (t === "avr") { var x = val(a, "amps"), y = val(b, "amps"); if (x && y && x !== y) notes.push(f("cmp_ch", "ok", { who: x > y ? 0 : 1, a: x, b: y })); }
  var missing = []; rows.forEach(function (r) { r.v.forEach(function (z, i) { if (!z) missing.push({ i: i, k: r.k }); }); });
  var pr = items.map(function (p) { return price(p, q.cur, q.own, q.fx); }), gap = null;
  if (pr[0].v != null && pr[1].v != null) {
    var diff = Math.abs(pr[0].v - pr[1].v), hi = pr[0].v > pr[1].v ? 0 : 1, gains = notes.filter(function (n) { return n.data.who === hi && !/method/.test(n.code); }).length;
    gap = { v: diff, hi: hi, pct: round(diff / Math.min(pr[0].v, pr[1].v) * 100), gains: gains, code: diff / Math.min(pr[0].v, pr[1].v) < .1 ? "gap_small" : gains ? "gap_some" : "gap_none" };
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
  tired: ["volume_down", "eq_flat", "toe_out", "soft_first", "loudness_off"]
};
function fix(kind, results) {                       // results: {step: 'better'|'same'|'worse'|'skip'}
  var s = FIX[kind] || [], i, r = results || {}, done = [];
  for (i = 0; i < s.length; i++) { if (r[s[i]] === "better") return { solved: s[i], step: null, done: done.concat(s[i]), left: s.length - i - 1 }; if (!r[s[i]]) return { step: s[i], n: i + 1, of: s.length, done: done, left: s.length - i }; done.push(s[i]); }
  return { step: null, over: true, done: done, left: 0 };
}
/* A model that is not in the catalog: the visitor types what is printed on it. */
function custom(type, d) {
  var p = { id: "x-" + type, brand: "", model: d.name || "", type: type, custom: true, src: [], f: {} };
  if (type === "speaker") p.role = d.role || "bookshelf";
  if (d.sens > 0) p.f.sens = { v: +d.sens, c: "typed by you" }; if (d.z > 0) p.f.znom = { v: +d.z, c: "typed by you" };
  if (d.w > 0) p.f[type === "avr" || type === "amp" ? "w8" : "rms"] = { v: +d.w, c: "typed by you" };
  if (d.inputs && d.inputs.length) p.f.inputs = { v: d.inputs }; return p;
}
return { build: build, upgrade: upgrade, check: check, compare: compare, fix: fix, FIX: FIX, drive: drive, level: level, sensRange: sensRange, place: place, avrLayout: avrLayout, hybrid: hybrid, subTo: subTo, tvTo: tvTo, ttTo: ttTo, playerTo: playerTo, projTo: projTo, srcTo: srcTo, cartTo: cartTo, headTo: headTo, line: line, rate: rate, crossover: crossover, price: price, total: total, custom: custom, LAYOUTS: LAYOUTS, GOALS: GOALS, NEED: NEED, val: val, has: has, worst: worst, needs: needs };
});
