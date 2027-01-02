/* Small calculators for pages and for other sites (29.12.2026). No rule lives here: every figure comes from GearEngine (gear/engine.js), so a change there
   changes the calculators too. Works in any <div class="gc" data-calc="amp|spl|layout|sub|compare" data-lang="en|es">.
   Start values: data-q="w=50&s=87&d=3" or the page's own address. In a widget (data-embed="1") nothing is counted and nothing is stored.
   Names, figures and the engine's sentences come from /growth/lite.json, written by growth/pages.py. */
(function (root, make) { if (typeof module === "object" && module.exports) module.exports = make(require("../gear/engine.js")); else root.GearCalc = make(root.GearEngine); })(typeof self !== "undefined" ? self : this, function (E) {
"use strict";
var FT = 0.3048, KINDS = ["amp", "spl", "layout", "sub", "compare"];
function r1(x) { return Math.round(x * 10) / 10; }
function fill(s, d) { return String(s).replace(/\{(\w+)\}/g, function (m, k) { return d && d[k] != null ? d[k] : ""; }).replace(/ +/g, " ").replace(/ \./g, ".").replace(/(^|[^\d.,])(\d+(?:[.,]\d+)?)–\2(?![\d.,]\d|\d)/g, "$1$2"); }
function nm(p) { return p.custom ? p.model : p.brand + " " + p.model; }
function money(v, cur, L) { var s = Math.round(v).toLocaleString(L === "es" ? "es-ES" : "en-US"); return L === "es" ? s + "\u00a0" + { EUR: "€", GBP: "£", USD: "US$" }[cur] : { EUR: "€", GBP: "£", USD: "$" }[cur] + s; }

/* The measuring conditions are stored in English. A Spanish sentence says that they differ, without quoting them. */
var METHOD = { cmp_sens_method: "Los datos de sensibilidad se midieron en condiciones distintas, así que la diferencia de volumen es aproximada.", cmp_fr_method: "Los datos de graves se midieron de forma distinta: no demuestran cuál baja más." };
function say(x, t, L, who, ft) {                    // t = the engine's texts of one language (code, io)
  var d = Object.assign({}, x.data), s = t.code[x.code]; if (!s) throw Error("no text for " + x.code + " " + L);
  if (L === "es" && METHOD[x.code]) return METHOD[x.code];
  if (d.values) d.values = d.values.join(" / ");
  if (d.z || d.zm) { d.z = d.z ? d.z + " Ω" : ""; d.zm = d.zm ? (d.z ? ", " : "") + (L === "es" ? "mínimo " : "minimum ") + d.zm + " Ω" : ""; }
  if (d.who != null && who) d.who = who[d.who]; if (d.hard != null && who) d.hard = who[d.hard];
  if (x.code === "tv_check") { d.arc = d.arc ? "HDMI " + d.arc : ""; d.opt = d.opt ? (d.arc ? (L === "es" ? "y óptico" : "and optical") : L === "es" ? "cable óptico" : "optical") : ""; }
  if (x.code === "dig_ok" && t.io) d.k = t.io[d.k] || d.k;
  if (ft && typeof d.dist === "number") { d.dist = Math.round(d.dist / FT); s = s.replace("{dist} m", "{dist} ft"); }
  if (L === "es") ["d", "db", "x", "dist", "slo", "shi", "dp", "e", "a"].forEach(function (k) { if (typeof d[k] === "number") d[k] = String(d[k]).replace(".", ","); });
  return fill(s, d);
}

/* ---- the five questions, without a page ---- */
var ROOM = { bare: { open: "no", soft: "no" }, mid: {}, soft: { open: "yes", soft: "yes" } };
function spl(i) {                                   // {w: watts at 8 ohm, s: dB sensitivity, d: metres, v: low|mid|high, room}
  var sp = E.custom("speaker", { sens: i.s }), need = E.NEED[i.v || "mid"], room = ROOM[i.room || "mid"], at = function (d) { return E.level(sp, i.w, d, room); }, L = at(i.d); if (!L) return null;
  var g = 10 * Math.log(i.w) / Math.LN10, w = function (x) { return Math.pow(10, (need - (x - g)) / 10); };
  return { lo: L.lo, hi: L.hi, need: need, verdict: L.lo >= need ? "ok" : L.hi >= need + 1 ? "edge" : L.hi >= need ? "top" : "short", wmin: w(L.hi), wsafe: w(L.lo), rows: [2, 3, 4, 5].map(function (d) { var x = at(d); return { d: d, lo: x.lo, hi: x.hi }; }) };
}
function amp(i) {                                   // {a: amplifier or receiver, sp: speaker, d, v, room}
  return E.drive(i.a, i.sp, i.d, i.v || "mid", ROOM[i.room || "mid"]);
}
function own4(w, w4) { var a = E.custom("amp", { w: w, name: "" }); if (w4) a.f.w4 = { v: w4, c: "typed by you" }; return a; }
function layout(i) { var p = E.place(i), ok = p.filter(function (x) { return x.level === "ok"; }); return { list: p, best: ok.length ? ok[ok.length - 1].id : "" }; }
function sub(i) {                                   // {sp or hz, box, sb, big, v}
  var sp = i.sp || { type: "speaker", f: { fr: { v: [i.hz, 20000], c: "±3 dB" } }, src: [] }, c = E.crossover(sp), out = [];
  if (i.box && i.sb) out = E.subTo(i.box, i.sb).findings;
  if (i.sb) { var f = E.subFit(i.sb, { size: i.big ? "l" : "m", loud: i.v || "mid" }); if (f) out = out.concat(f); }
  return { cross: c, findings: out };
}
function compare(i) { return E.compare([i.x, i.y], { cur: i.cur, fx: i.fx, country: i.country, own: {} }); }

/* ---- texts ---- */
var U = {
  en: { pick: "Type a brand or model", typed: "Not listed? Type its numbers", listed: "Choose from the list", none: "No match. Type its numbers instead.", amp: "Amplifier or receiver", spk: "Speakers", sub: "Subwoofer", w: "Power per channel at 8 Ω (W)", w4: "Published power at 4 Ω (W), if any", s: "Sensitivity (dB, 2.83 V / 1 m)", z: "Impedance (Ω)", d: "Distance to your seat", m: "m", ft: "ft",
    v: "How loud", vs: { low: "Quiet evening", mid: "Lively", high: "Cinema-like" }, room: "Room", rooms: { bare: "Closed, bare walls", mid: "Ordinary", soft: "Open or well furnished" },
    lv: { ok: "This works", cond: "Works, with a point to mind", need: "Needs one more thing", unk: "One fact is missing", no: "Do not connect it this way" }, splv: { ok: "Enough power, with reserve", edge: "Uncertain: the target lies inside the estimate", top: "Borderline, no proven reserve", short: "Too little for that level" },
    splt: "Peaks of about {lo}–{hi} dB at your seat from two speakers. This level needs about {need} dB.", splw: "To be on the safe side at this distance you would need about {a} W per channel; in a favourable room about {b} W.", splh: ["Distance", "Peaks, two speakers"], spln: "An estimate from published figures, shown as a range because rooms differ. It is not a hearing-safety limit.",
    sofa: "Sofa", sofas: { wall: "Against the wall", free: "Space behind it" }, sides: "Room for speakers at the sides", sidess: { both: "Both sides", one: "One side", none: "None" }, ceil: "Speakers in or on the ceiling", yn: { yes: "Yes", no: "No" }, nb: "Neighbours through the wall or floor", best: "{id} fits your room without conditions.", nobest: "Every layout needs a compromise here.",
    hz: "Lowest frequency on the data sheet (Hz)", crossh: "Start the crossover at about {hz} Hz", crossp: "Based on {from} Hz from the data sheet. Set the speakers to Small, play one song, then compare one step lower and one step higher. This value is for these speakers only: a centre or surrounds have their own, if your receiver allows it. At 90 Hz or more, keep the subwoofer near the front speakers. If it stands near your seat, start at 80 Hz or lower.", crossn: "We have no lowest frequency on file for this speaker. Type it if you know it, or start at 80 Hz.", conn: "How the subwoofer connects", big: "Large or open room", big2: "Yes",
    x: "First model", y: "Second model", kind: "Compare", kinds: { speaker: "Speakers", amp: "Amplifiers", avr: "AV receivers", sub: "Subwoofers" }, miss: "not in our source", rows: { sens: "Sensitivity (dB)", znom: "Impedance (Ω)", fr: "Frequency range (Hz)", ampw: "Amplifier power, maker's advice (W)", w8: "Power at 8 Ω (W)", w4: "Power at 4 Ω (W)", amps: "Amplifier channels", subs: "Subwoofer outputs", rms: "Power (W)", drv: "Driver (inch)", price: "Shop price on file" },
    src: "Sources", nomatch: "Not a proven match", find: "Find an amplifier that suits these speakers", more: "Check the whole system", copy: "Copy a link to this result", copied: "Copied", wait: "Loading models…", fail: "The model list did not load. You can still type the numbers.", ask: "Choose or fill in both to see the answer." },
  es: { pick: "Escribe una marca o un modelo", typed: "¿No está? Escribe sus datos", listed: "Elegir de la lista", none: "Sin resultados. Escribe sus datos.", amp: "Amplificador o receptor", spk: "Altavoces", sub: "Subwoofer", w: "Potencia por canal a 8 Ω (W)", w4: "Potencia publicada a 4 Ω (W), si la hay", s: "Sensibilidad (dB, 2,83 V / 1 m)", z: "Impedancia (Ω)", d: "Distancia a tu asiento", m: "m", ft: "pies",
    v: "Volumen", vs: { low: "Noche tranquila", mid: "Animado", high: "Como en el cine" }, room: "Sala", rooms: { bare: "Cerrada, paredes desnudas", mid: "Normal", soft: "Abierta o con muchos muebles" },
    lv: { ok: "Funciona", cond: "Funciona, con un punto a vigilar", need: "Falta una pieza más", unk: "Falta un dato", no: "No lo conectes así" }, splv: { ok: "Potencia suficiente y con reserva", edge: "Incierto: el objetivo cae dentro de la estimación", top: "En el límite, sin reserva demostrada", short: "Se queda corto para ese volumen" },
    splt: "Picos de unos {lo}–{hi} dB en tu asiento con dos altavoces. Ese volumen pide unos {need} dB.", splw: "Para ir sobre seguro a esta distancia harían falta unos {a} W por canal; en una sala favorable, unos {b} W.", splh: ["Distancia", "Picos, dos altavoces"], spln: "Es una estimación con datos publicados y va en forma de rango porque cada sala es distinta. No es un límite de seguridad para el oído.",
    sofa: "Sofá", sofas: { wall: "Contra la pared", free: "Con espacio detrás" }, sides: "Sitio para altavoces a los lados", sidess: { both: "Los dos lados", one: "Un lado", none: "Ninguno" }, ceil: "Altavoces en el techo", yn: { yes: "Sí", no: "No" }, nb: "Vecinos tras la pared o el suelo", best: "{id} encaja en tu sala sin condiciones.", nobest: "Aquí todas las configuraciones piden ceder en algo.",
    hz: "Frecuencia más baja de la ficha (Hz)", crossh: "Empieza con el corte en unos {hz} Hz", crossp: "Sale de los {from} Hz de la ficha. Pon los altavoces en Small, escucha una canción y compara un paso más abajo y uno más arriba. Este valor es solo para estos altavoces: el central y los surround tienen el suyo, si tu receptor lo permite. Con 90 Hz o más, deja el subwoofer cerca de los frontales. Si está junto a tu asiento, empieza en 80 Hz o menos.", crossn: "No tenemos la frecuencia más baja de este altavoz. Escríbela si la sabes, o empieza en 80 Hz.", conn: "Cómo se conecta el subwoofer", big: "Sala grande o abierta", big2: "Sí",
    x: "Primer modelo", y: "Segundo modelo", kind: "Comparar", kinds: { speaker: "Altavoces", amp: "Amplificadores", avr: "Receptores AV", sub: "Subwoofers" }, miss: "no consta en nuestra fuente", rows: { sens: "Sensibilidad (dB)", znom: "Impedancia (Ω)", fr: "Respuesta en frecuencia (Hz)", ampw: "Potencia que aconseja el fabricante (W)", w8: "Potencia a 8 Ω (W)", w4: "Potencia a 4 Ω (W)", amps: "Canales de amplificación", subs: "Salidas de subwoofer", rms: "Potencia (W)", drv: "Altavoz (pulgadas)", price: "Precio de tienda guardado" },
    src: "Fuentes", nomatch: "No está demostrado que encajen", find: "Buscar un amplificador adecuado para estos altavoces", more: "Comprobar todo el equipo", copy: "Copiar enlace a este resultado", copied: "Copiado", wait: "Cargando modelos…", fail: "No se ha cargado la lista. Aún puedes escribir los datos.", ask: "Elige o rellena los dos para ver la respuesta." } };
var ROWS = { speaker: ["sens", "znom", "fr", "ampw"], amp: ["w8", "w4"], avr: ["amps", "w8", "w4", "subs"], sub: ["fr", "rms", "drv"] };
var ROUTE = { en: { check: "check-compatibility", build: "build-a-system", compare: "compare", find: "amplifier-for-my-speakers" }, es: { check: "comprobar-compatibilidad", build: "montar-un-sistema", compare: "comparar", find: "amplificador-para-mis-altavoces" } };

/* Address of the full tool with the same answers. Letters as in gear/app.js KEYS. */
function toolLink(kind, L, s, tag, clash) {
  var r = clash ? "find" : kind === "layout" ? "build" : kind === "compare" ? "compare" : "check", q = [], put = function (k, v) { if (v) q.push(k + "=" + encodeURIComponent(v)); };
  if (clash) { put("sp", s.sp); put("m", s.d); put("v", s.v); return "/" + L + "/audio/" + ROUTE[L].find + "?" + q.join("&") + (tag ? "&" + tag : ""); }
  if (kind === "amp" || kind === "sub") { put("s", "line"); put("bx", s.a); put("sp", s.sp); if (kind === "sub") put("sb", s.sb); else { put("m", s.d); put("v", s.v); } }
  if (kind === "layout") { put("g", "movies"); put("so", s.sofa); put("si", s.sides); put("ce", s.ceil); put("nb", s.nb); }
  if (kind === "spl") { put("s", "line"); put("m", s.d); put("v", s.v); }
  if (kind === "compare") { put("ma", s.x); put("mb", s.y); }
  return "/" + L + "/audio/" + ROUTE[L][r] + "?" + q.join("&") + (tag ? "&" + tag : "");
}

/* ---- page ---- */
var DATA = null;
function load() { return DATA = DATA || fetch("/growth/lite.json" + (V ? "?v=" + V : "")).then(function (r) { if (!r.ok) throw Error(r.status); return r.json(); }); }
var V = typeof document !== "undefined" && document.currentScript ? (document.currentScript.src.split("v=")[1] || "") : "", SEQ = 0;
function el(t, x, c) { var n = document.createElement(t); if (x != null) n.textContent = x; if (c) n.className = c; return n; }
function add(p) { for (var i = 1; i < arguments.length; i++) if (arguments[i]) p.appendChild(arguments[i]); return p; }
function parse(q) { var o = {}; new URLSearchParams(q || "").forEach(function (v, k) { o[k] = v; }); return o; }
function count(kind, L) {                           // one page view of /ev/<lang>-calc-<kind> in cookieless statistics, on our own site only; same limits as count() in gear/app.js
  try { if (localStorage.getItem("ga_me")) return; } catch (x) { }
  if (navigator.globalPrivacyControl || navigator.webdriver || !/(^|\.)dealim\.net$/.test(location.hostname)) return;
  var f = document.createElement("iframe"); f.src = "/ev/" + L + "-calc-" + kind; f.title = ""; f.setAttribute("aria-hidden", "true"); f.tabIndex = -1; f.style.cssText = "position:absolute;width:1px;height:1px;border:0;opacity:0;pointer-events:none"; document.body.appendChild(f); setTimeout(function () { f.remove(); }, 9000);
}

function mount(box) {
  var kind = box.getAttribute("data-calc"), L = box.getAttribute("data-lang") === "es" ? "es" : "en", u = U[L], emb = box.getAttribute("data-embed") === "1", id = "gc" + (++SEQ) + "-";
  if (KINDS.indexOf(kind) < 0) return;
  var S = Object.assign({ d: "3", v: "mid", room: "mid", ft: L === "en" && /^en-(US|LR)/i.test(navigator.language || "") ? "1" : "", kind: "speaker" }, parse(box.getAttribute("data-q")), box.getAttribute("data-own") === "0" ? {} : parse(location.search)), items = [], by = {}, t = null, fx = null, touched = false;
  if (!(+S.d >= 1 && +S.d <= 12)) S.d = "3";
  if (!u.vs[S.v]) S.v = "mid"; if (!u.rooms[S.room]) S.room = "mid"; if (!u.kinds[S.kind]) S.kind = "speaker";
  box.textContent = ""; var form = el("form", null, "gcf"), out = el("div", null, "gco"); out.setAttribute("aria-live", "polite"); form.addEventListener("submit", function (x) { x.preventDefault(); }); add(box, form, out);
  function set(k, v) { if (v == null || v === "") delete S[k]; else S[k] = String(v); if (!touched) { touched = true; if (!emb) count(kind, L); } show(); }
  function lab(text, node, k) { node.id = id + k; var l = el("label", text); l.htmlFor = node.id; return add(el("div", null, "gcl"), l, node); }
  function num(k, text, lo, hi, step) { var n = el("input"); n.type = "number"; n.inputMode = "decimal"; n.min = lo; n.max = hi; n.step = step || "any"; if (S[k]) n.value = S[k]; n.addEventListener("input", function () { set(k, +n.value >= lo && +n.value <= hi ? n.value : ""); }); return lab(text, n, k); }
  function sel(k, text, o, empty) { var n = el("select"); if (empty) n.appendChild(el("option", "–")).value = ""; Object.keys(o).forEach(function (v) { var x = el("option", o[v]); x.value = v; n.appendChild(x); }); n.value = S[k] || ""; n.addEventListener("change", function () { set(k, n.value); if (k === "kind") { delete S.x; delete S.y; draw(); show(); } }); return lab(text, n, k); }
  function dist() {
    var w = el("div", null, "gcl"), l = el("label", u.d), n = el("input"), b = el("select"); n.id = id + "d"; l.htmlFor = n.id; n.type = "number"; n.inputMode = "decimal"; n.step = "any"; b.setAttribute("aria-label", u.m + " / " + u.ft);
    [["", u.m], ["1", u.ft]].forEach(function (x) { b.appendChild(el("option", x[1])).value = x[0]; }); b.value = S.ft || ""; function put() { n.value = S.ft ? Math.round(S.d / FT) : r1(+S.d); n.min = S.ft ? 3 : 1; n.max = S.ft ? 39 : 12; } put();
    n.addEventListener("input", function () { var m = +n.value * (S.ft ? FT : 1); if (m >= .9 && m <= 12.1) set("d", r1(m)); }); b.addEventListener("change", function () { if (b.value) S.ft = "1"; else S.ft = ""; put(); show(); }); return add(w, l, add(el("div", null, "gcr"), n, b));
  }
  function pick(k, text, types, typed) {             // search in the model list, or typed numbers
    var w = el("div", null, "gcl gcp"), n = el("input"), ul = el("div", null, "gcs"), l = el("label", text); n.id = id + k; l.htmlFor = n.id; n.type = "text"; n.autocomplete = "off"; n.placeholder = u.pick; ul.hidden = true; if (S[k] && by[S[k]]) n.value = nm(by[S[k]]);
    function list() {
      var q = n.value.toLowerCase().split(/\s+/).filter(Boolean); ul.textContent = ""; if (!q.length) { ul.hidden = true; return; }
      var hit = items.filter(function (p) { var s = nm(p).toLowerCase(), z = s.replace(/[^a-z0-9]/g, ""); return types.indexOf(p.type) > -1 && q.every(function (x) { return s.indexOf(x) > -1 || z.indexOf(x.replace(/[^a-z0-9]/g, "") || "~") > -1; }); }).slice(0, 8);
      hit.forEach(function (p) { var b = el("button", nm(p)); b.type = "button"; b.addEventListener("click", function () { n.value = nm(p); ul.hidden = true; set(k, p.id); n.focus(); }); ul.appendChild(b); });
      if (!hit.length) ul.appendChild(el("p", typed ? u.none : u.none.split(".")[0] + ".")); ul.hidden = false;
    }
    n.addEventListener("input", function () { if (S[k]) set(k, ""); list(); }); n.addEventListener("keydown", function (x) { if (x.key === "Enter") { x.preventDefault(); var b = ul.querySelector("button"); if (!ul.hidden && b) b.click(); } if (x.key === "Escape") ul.hidden = true; });
    add(w, l, n, ul);
    if (typed) { var d = el("details"), any = typed.some(function (x) { return S[x[0]]; }); d.open = any && !S[k]; add(d, el("summary", u.typed)); typed.forEach(function (x) { d.appendChild(num(x[0], x[1], x[2], x[3])); }); d.addEventListener("input", function () { if (S[k]) { n.value = ""; set(k, ""); } }); w.appendChild(d); }
    return w;
  }
  function draw() {
    form.textContent = "";
    if (kind === "spl") add(form, num("w", u.w, 1, 2000), num("s", u.s, 70, 115), dist(), sel("v", u.v, u.vs), sel("room", u.room, u.rooms));
    if (kind === "amp") add(form, pick("a", u.amp, ["amp", "avr"], [["w", u.w, 1, 2000], ["w4", u.w4, 1, 4000]]), pick("sp", u.spk, ["speaker"], [["s", u.s, 70, 115], ["z", u.z, 1, 32]]), dist(), sel("v", u.v, u.vs));
    if (kind === "layout") add(form, sel("sofa", u.sofa, u.sofas, 1), sel("sides", u.sides, u.sidess, 1), sel("ceil", u.ceil, u.yn, 1), sel("nb", u.nb, u.yn, 1));
    if (kind === "sub") add(form, pick("sp", u.spk, ["speaker"], [["hz", u.hz, 15, 300]]), pick("a", u.amp, ["amp", "avr"]), pick("sb", u.sub, ["sub"]), sel("big", u.big, { "1": u.big2 }, 1));
    if (kind === "compare") add(form, sel("kind", u.kind, u.kinds), pick("x", u.x, [S.kind]), pick("y", u.y, [S.kind]));
  }
  function head(lv, text) { out.appendChild(add(el("p", null, "gch " + lv), el("b", text))); }
  function lines(a) { var l = el("ul"); a.forEach(function (x) { l.appendChild(el("li", x)); }); if (a.length) out.appendChild(l); }
  function table(h, rows) { var w = el("div", null, "gcw"), b = el("table"), r = add(el("thead"), el("tr")); h.forEach(function (x) { var c = el("th", x); c.scope = "col"; r.firstChild.appendChild(c); }); var tb = el("tbody"); rows.forEach(function (x) { var tr = el("tr"); x.forEach(function (c, i) { var n = el(i ? "td" : "th", c); if (!i) n.scope = "row"; tr.appendChild(n); }); tb.appendChild(tr); }); out.appendChild(add(w, add(b, r, tb))); }
  function srcs(ps) { var p = el("p", u.src + ": ", "gcn"), n = 0; ps.forEach(function (x) { if (x && x.src && x.src[0]) { if (n++) p.appendChild(document.createTextNode(" · ")); var a = el("a", nm(x) + " (" + x.src[0].d + ")"); a.href = x.src[0].u; a.target = "_blank"; a.rel = "noopener nofollow"; p.appendChild(a); } }); if (n) out.appendChild(p); }
  function foot() {
    var p = el("p", null, "gca"), a = el("a", (bad ? u.find : u.more) + " →"); a.href = toolLink(kind, L, S, emb ? "ref=aud_embed_" + kind : "slot=calc_" + kind, bad); if (emb) { a.target = "_blank"; a.rel = "noopener"; } p.appendChild(a);
    if (!emb && navigator.clipboard) { var b = el("button", u.copy); b.type = "button"; b.addEventListener("click", function () { var keep = { amp: "a sp w w4 s z d v", spl: "w s d v room", layout: "sofa sides ceil nb", sub: "sp hz a sb big", compare: "kind x y" }[kind].split(" "), z = new URLSearchParams(); keep.forEach(function (k) { if (S[k]) z.set(k, S[k]); }); var c = document.querySelector('link[rel="canonical"]'); navigator.clipboard.writeText((c ? c.href : location.origin + location.pathname) + "?" + z + "&ref=aud_share").then(function () { b.textContent = u.copied; }); }); p.appendChild(b); }
    out.appendChild(p);
  }
  function mt(d) { return S.ft ? Math.round(d / FT) + " " + u.ft : String(d) + " " + u.m; }
  function show() { paint(); if (emb && window.parent !== window) window.parent.postMessage({ gcH: Math.ceil(document.body.getBoundingClientRect().height) + 2 }, "*"); }      // only the frame's own height, for pages that chose the automatic height
  var bad = false;
  function paint() {
    out.textContent = ""; bad = false; var r, a, sp;
    if (kind === "spl") {
      if (!S.w || !S.s) return out.appendChild(el("p", u.ask, "gcn"));
      r = spl({ w: +S.w, s: +S.s, d: +S.d, v: S.v, room: S.room }); head({ ok: "ok", edge: "cond", top: "cond", short: "no" }[r.verdict], u.splv[r.verdict]); lines([fill(u.splt, { lo: Math.round(r.lo), hi: Math.round(r.hi), need: r.need }), fill(u.splw, { a: watt(r.wsafe), b: watt(r.wmin) })]);
      table(u.splh, r.rows.map(function (x) { return [mt(x.d), Math.round(x.lo) + "–" + Math.round(x.hi) + " dB"]; })); out.appendChild(el("p", u.spln, "gcn"));
    } else if (!t) return out.appendChild(el("p", u.wait, "gcn"));
    else if (kind === "amp") {
      a = by[S.a] || (S.w ? own4(+S.w, +S.w4 || 0) : null); sp = by[S.sp] || (S.s || S.z ? E.custom("speaker", { sens: +S.s, z: +S.z }) : null); if (!a || !sp) return out.appendChild(el("p", u.ask, "gcn"));
      r = amp({ a: a, sp: sp, d: +S.d, v: S.v }); bad = !!(r.fit && r.fit.block) && !E.noPower(a); head(bad && r.verdict !== "no" ? "unk" : r.verdict, bad && r.verdict !== "no" ? u.nomatch : u.lv[r.verdict]); lines(r.findings.map(function (x) { return say(x, t, L, null, S.ft); })); srcs([by[S.a], by[S.sp]]);
    } else if (kind === "layout") {
      r = layout({ sofa: S.sofa, sides: S.sides, ceil: S.ceil, nb: S.nb }); head(r.best ? "ok" : "cond", r.best ? fill(u.best, { id: r.best }) : u.nobest); var hard = { no_sides: 1, sofa_wall_7: 1 }, l = out.appendChild(el("ul", null, "gcy"));
      r.list.forEach(function (x) { var w = x.level === "no" ? x.why.filter(function (k) { return hard[k]; }) : x.why; l.appendChild(add(el("li", null, x.level), el("b", x.id), document.createTextNode(" " + t.lv[x.level] + (w.length ? ": " + w.map(function (k) { return t.why[k]; }).join("; ") + "." : ". " + t.lay[x.id])))); });
    } else if (kind === "sub") {
      sp = by[S.sp]; if (!sp && !S.hz) return out.appendChild(el("p", u.ask, "gcn"));
      r = sub({ sp: sp, hz: +S.hz, box: by[S.a], sb: by[S.sb], big: S.big }); head(r.cross ? "ok" : "unk", r.cross ? fill(u.crossh, r.cross) : u.crossn); if (r.cross) lines([fill(u.crossp, r.cross)]);
      if (r.findings.length) { out.appendChild(el("p", null)).appendChild(el("b", u.conn)); lines(r.findings.map(function (x) { return say(x, t, L); })); } srcs([sp, by[S.a], by[S.sb]]);
    } else {
      var x = by[S.x], y = by[S.y]; if (!x || !y || x === y || x.type !== y.type) return out.appendChild(el("p", u.ask, "gcn"));
      var cur = L === "es" ? "EUR" : "USD", who = [nm(x), nm(y)]; r = compare({ x: x, y: y, cur: cur, fx: fx }); lines(r.notes.map(function (n) { return say(n, t, L, who); }).concat(r.gap ? [fill(t.gap[r.gap.code], { pct: r.gap.pct, v: money(r.gap.v, cur, L), gains: r.gap.gains })] : []));
      var cell = function (p, k) { var z = p.f[k]; return !z ? u.miss : Array.isArray(z.v) ? z.v[1] == null && z.v.length === 2 ? "≥ " + z.v[0] : z.v.join("–") : String(z.v).replace(".", L === "es" ? "," : "."); };
      table([""].concat(who), ROWS[x.type].map(function (k) { return [u.rows[k], cell(x, k), cell(y, k)]; }).concat([[u.rows.price].concat(r.prices.map(function (p) { return p.v == null ? u.miss : (p.kind === "est" ? "≈ " : "") + money(p.v, cur, L); }))])); srcs([x, y]);
    }
    foot();
  }
  draw(); show(); if (emb) { window.addEventListener("resize", function () { show(); }); box.addEventListener("toggle", function () { show(); }, true); }
  if (kind !== "spl") load().then(function (j) { items = j.items; items.forEach(function (p) { by[p.id] = p; }); t = j.t[L]; fx = j.fx; draw(); show(); }, function () { out.textContent = ""; out.appendChild(el("p", u.fail, "gcn")); });
}
function watt(x) { return x < 10 ? Math.max(1, Math.round(x)) : x < 100 ? Math.round(x / 5) * 5 : x < 1000 ? Math.round(x / 10) * 10 : Math.round(x / 100) * 100; }
if (typeof document !== "undefined") { var go = function () { Array.prototype.forEach.call(document.querySelectorAll(".gc[data-calc]"), mount); }; if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go(); }
return { KINDS: KINDS, U: U, spl: spl, amp: amp, own4: own4, layout: layout, sub: sub, compare: compare, say: say, fill: fill, money: money, watt: watt, toolLink: toolLink, mount: mount };
});
