/* Screens of the audio advisor. Needs gear/engine.js and gear/i18n.js. No account, no cookies, nothing leaves the page:
   answers live in the address bar (so a result can be shared on purpose) and in localStorage (so a visitor can come back). */
(function () {
"use strict";
var root = document.getElementById("ga"); if (!root) return;
var L = document.documentElement.lang === "es" ? "es" : "en", E = window.GearEngine, T = window.GearText[L], fill = window.GearText.fill, C = null, CFG = JSON.parse(root.dataset.cfg || "{}"), FIXED = root.dataset.route || "";
var U = {
  en: { more: "More options", less: "", go: "See my options", dk: "I don't know", any: "Not sure", next: "Next step", src: "Source", srcs: "Where this comes from", copy: "Copy as text", copied: "Copied ✓", share: "Copy link to this result", img: "Save as image", undo: "To undo", again: "Start again", price: "Your local price", total: "Total", est: "estimate", miss: "no price", perp: "for the pair", x2: "×2", chg: "Change answers",
    t: { build: "Build my first system", upgrade: "Improve what I have", check: "Check a match", fix: "Fix a sound problem", compare: "Compare models" },
    s: { build: "Up to three systems that fit your room and budget", upgrade: "What to keep, what to try for free, what to buy next, if anything", check: "TV, amplifier, speakers, subwoofer: cables and limits", fix: "One change at a time, and how to undo it", compare: "Two or three models: what the difference means at home" },
    q: { goal: "What do you want to feel?", budget: "How much do you want to spend in total?", dist: "How far do you sit from the TV or speakers?", loud: "How loud do you listen?", sofa: "Where is the sofa?", sides: "Is there room for speakers beside you?", nb: "Neighbours close by?", ceil: "Can you mount speakers in or on the ceiling?", open: "Is the room open to a kitchen or hall?", use: "What will you use it for most?", have: "What do you already have?", want: "What would you like to improve?", source: "Where does the sound come from?", box: "Amplifier, receiver or soundbar", amp2: "Separate stereo amplifier (only if you add one to a receiver)", spk: "Speakers", sub: "Subwoofer", tvm: "TV model (optional)", what: "What bothers you?", a: "First model", b: "Second model", c: "Third model (optional)", center: "Is there a place for a speaker under or over the TV?", lay: "Which layout do you have in mind?" },
    o: { goal: [["speech", "🗣️", "Understand speech without turning it up"], ["movies", "🎬", "Feel like I'm at the cinema"], ["music", "🎤", "Feel like I'm at the concert"], ["both", "🎧", "Films and music, equally"], ["simple", "🔌", "Better sound with one cable"]], loud: [["low", "🌙", "Quiet evenings"], ["mid", "🔊", "Normal, lively at times"], ["high", "🎉", "Loud, like a cinema"]], sofa: [["wall", "sofaWall", "Against the wall"], ["free", "sofaFree", "With space behind it"]], sides: [["both", "sidesBoth", "On both sides"], ["one", "sidesOne", "On one side only"], ["none", "sidesNone", "No"]], nb: [["yes", "nbYes", "Yes, thin walls"], ["no", "nbNo", "No"]], ceil: [["yes", "ceilYes", "Yes"], ["no", "ceilNo", "No"]], open: [["yes", "openYes", "Yes, open"], ["no", "openNo", "No, a closed room"]], use: [["tv", "📺", "TV and films"], ["music", "💿", "Music"], ["mix", "🎛️", "Both"]], want: [["speech", "🗣️", "Clearer speech"], ["bass", "🥁", "Better bass"], ["loud", "🔊", "More volume without strain"], ["surround", "🎬", "Sound around me"], ["clear", "✨", "A clearer, wider picture"]], source: [["tv", "📺", "TV"], ["tt", "💿", "Turntable"], ["pc", "💻", "Computer"], ["phone", "📱", "Phone"], ["line", "🎚️", "Player with RCA"]], what: [["speech", "🗣️", "I can't make out speech"], ["bass", "🥁", "Bass booms or disappears"], ["place", "📐", "Sound comes from the wrong place"], ["lr", "↔️", "Left and right are wrong or uneven"], ["sync", "👄", "Lips and sound don't match"], ["tired", "😣", "Listening makes me tired"]], center: [["yes", "", "Yes"], ["no", "", "No"]] },
    m: "metres", ph: "Type a brand or model", nl: "My model isn't listed", nl2: "Type what is printed on the back. Leave out what you don't know.", ns: "Sensitivity (dB)", nz: "Impedance (ohm)", nw: "Power per channel (W)", ni: "Inputs it has", add: "Add this model", br: "Brand we should add next (counted, without anything about you)", rm: "remove",
    none: "Nothing in our price list fits this budget honestly.", none2: "The cheapest system we have a dated price for is {p} at {v}. Try the free steps first, type a local price, or change the budget.", bn: "Why this one", bc: "Watch out", split: "Where the money goes", saver: "The cheaper way", cab: "Cables and stands are not included.", pnote: "Prices: {m}, read {d}. Shop prices change; {e}check your local shop and type its price to recalculate.", enote: "“estimate” means converted from a US price without local tax differences; ",
    now: "What we would do", keep: "Keep", freeh: "Try first, free", lim: "What limits you today", nb: "Next purchase", eqh: "Room calibration on your receiver", nomodel: "Add at least one model, or say that it isn't listed.",
    pick2: "Choose two models of the same kind.", prac: "What it means at home", tbl: "Verified data", mis: "Not published or not verified", gaph: "Is the price gap justified?", nogap: "We don't have a dated price for both, so we don't judge the gap. Type your local prices:",
    step: "Step {n} of up to {o}", did: "Play the same scene or song again, at the same volume. Now:", better: "Better", same: "No change", worse: "Worse", skip: "Not now", solved: "Keep this change: {s}.", solved2: "If the problem comes back in only one programme, that programme's mix is the cause.", over: "None of the reversible steps settled it.", over2: "The cause is probably the recording, a fault, or the room itself. If one speaker stays silent or crackles after swapping the cables, have it checked. If speech is hard to follow everywhere, also in person, a hearing check is worth more than any speaker.", undoW: "Undo it now: ", hist: "What you tried",
    adv: "Which layout fits my room? 2.0 to 7.1.4", advp: "The first number counts speakers at ear height, the second the bass channel, the third the speakers above you. “.2” on a receiver usually means two subwoofer sockets, not two bass channels.", ear: "ear height", hgt: "height", bas: "bass", limit: "These are placement rules of thumb. Nobody can predict your room's sound from a form.",
    crossn: "Starting point for the crossover: {hz} Hz (the speakers are rated from {from} Hz). Measure or listen, then adjust. LFE is the separate effects channel in films; bass management also sends the low part of the other channels to the sub.", verd: { ok: "This works.", cond: "This works if you mind the points marked below.", need: "This works once you add the missing part.", unk: "We can't confirm this yet: one fact is missing.", no: "Don't connect it this way." }, conf: "Verified {d}", cu: "typed by you", txt: "Text of this result" },
  es: { more: "Más opciones", less: "", go: "Ver mis opciones", dk: "No lo sé", any: "No estoy seguro", next: "Siguiente paso", src: "Fuente", srcs: "De dónde sale esto", copy: "Copiar como texto", copied: "Copiado ✓", share: "Copiar enlace a este resultado", img: "Guardar como imagen", undo: "Para deshacerlo", again: "Empezar de nuevo", price: "Precio en tu tienda", total: "Total", est: "estimado", miss: "sin precio", perp: "la pareja", x2: "×2", chg: "Cambiar respuestas",
    t: { build: "Montar mi primer sistema", upgrade: "Mejorar lo que tengo", check: "Comprobar compatibilidad", fix: "Resolver un problema de sonido", compare: "Comparar modelos" },
    s: { build: "Hasta tres sistemas para tu salón y tu presupuesto", upgrade: "Qué conservar, qué probar gratis y qué comprar después, si hace falta", check: "Tele, amplificador, altavoces y subwoofer: cables y límites", fix: "Un cambio cada vez, y cómo deshacerlo", compare: "Dos o tres modelos: qué significa la diferencia en casa" },
    q: { goal: "¿Qué quieres sentir?", budget: "¿Cuánto quieres gastar en total?", dist: "¿A qué distancia te sientas de la tele o los altavoces?", loud: "¿A qué volumen escuchas?", sofa: "¿Dónde está el sofá?", sides: "¿Hay sitio para altavoces a tus lados?", nb: "¿Vecinos cerca?", ceil: "¿Puedes poner altavoces en el techo?", open: "¿El salón está abierto a la cocina o al pasillo?", use: "¿Para qué lo usarás más?", have: "¿Qué tienes ya?", want: "¿Qué te gustaría mejorar?", source: "¿De dónde sale el sonido?", box: "Amplificador, receptor o barra de sonido", amp2: "Amplificador estéreo aparte (solo si lo añades a un receptor)", spk: "Altavoces", sub: "Subwoofer", tvm: "Modelo de tele (opcional)", what: "¿Qué te molesta?", a: "Primer modelo", b: "Segundo modelo", c: "Tercer modelo (opcional)", center: "¿Cabe un altavoz debajo o encima de la tele?", lay: "¿Qué configuración tienes en mente?" },
    o: { goal: [["speech", "🗣️", "Entender los diálogos sin subir el volumen"], ["movies", "🎬", "Sentir que estoy en el cine"], ["music", "🎤", "Sentir que estoy en el concierto"], ["both", "🎧", "Cine y música por igual"], ["simple", "🔌", "Sonar mejor con un solo cable"]], loud: [["low", "🌙", "Noches tranquilas"], ["mid", "🔊", "Normal, a ratos animado"], ["high", "🎉", "Alto, como en el cine"]], sofa: [["wall", "sofaWall", "Contra la pared"], ["free", "sofaFree", "Con espacio detrás"]], sides: [["both", "sidesBoth", "A los dos lados"], ["one", "sidesOne", "Solo a un lado"], ["none", "sidesNone", "No"]], nb: [["yes", "nbYes", "Sí, paredes finas"], ["no", "nbNo", "No"]], ceil: [["yes", "ceilYes", "Sí"], ["no", "ceilNo", "No"]], open: [["yes", "openYes", "Sí, abierto"], ["no", "openNo", "No, es un cuarto cerrado"]], use: [["tv", "📺", "Tele y cine"], ["music", "💿", "Música"], ["mix", "🎛️", "Las dos cosas"]], want: [["speech", "🗣️", "Diálogos más claros"], ["bass", "🥁", "Mejores graves"], ["loud", "🔊", "Más volumen sin esfuerzo"], ["surround", "🎬", "Sonido a mi alrededor"], ["clear", "✨", "Una escena más clara y amplia"]], source: [["tv", "📺", "Tele"], ["tt", "💿", "Tocadiscos"], ["pc", "💻", "Ordenador"], ["phone", "📱", "Móvil"], ["line", "🎚️", "Reproductor con RCA"]], what: [["speech", "🗣️", "No entiendo los diálogos"], ["bass", "🥁", "Los graves retumban o desaparecen"], ["place", "📐", "El sonido sale de donde no debe"], ["lr", "↔️", "Izquierda y derecha cruzadas o desiguales"], ["sync", "👄", "La voz no cuadra con los labios"], ["tired", "😣", "Me canso al escuchar"]], center: [["yes", "", "Sí"], ["no", "", "No"]] },
    m: "metros", ph: "Escribe una marca o modelo", nl: "Mi modelo no aparece", nl2: "Escribe lo que pone detrás. Deja en blanco lo que no sepas.", ns: "Sensibilidad (dB)", nz: "Impedancia (ohmios)", nw: "Potencia por canal (W)", ni: "Entradas que tiene", add: "Añadir este modelo", br: "Marca que deberíamos añadir (se cuenta sin nada sobre ti)", rm: "quitar",
    none: "Nada de nuestra lista de precios encaja honestamente en este presupuesto.", none2: "El sistema más barato con precio fechado es {p}, por {v}. Prueba antes los pasos gratis, escribe un precio de tu tienda o cambia el presupuesto.", bn: "Por qué este", bc: "Ten en cuenta", split: "En qué se va el dinero", saver: "La vía más barata", cab: "Cables y soportes no incluidos.", pnote: "Precios: {m}, consultados el {d}. Los precios cambian; {e}mira tu tienda y escribe su precio para recalcular.", enote: "«estimado» es la conversión de un precio de EE. UU. sin diferencias de impuestos; ",
    now: "Qué haríamos", keep: "Conservar", freeh: "Primero, gratis", lim: "Qué te limita hoy", nb: "Próxima compra", eqh: "La calibración de tu receptor", nomodel: "Añade al menos un modelo o indica que no aparece.",
    pick2: "Elige dos modelos del mismo tipo.", prac: "Qué significa en casa", tbl: "Datos verificados", mis: "No publicado o sin verificar", gaph: "¿Se justifica la diferencia de precio?", nogap: "No tenemos precio fechado de los dos, así que no juzgamos la diferencia. Escribe los precios de tu tienda:",
    step: "Paso {n} de {o} como mucho", did: "Vuelve a poner la misma escena o canción, al mismo volumen. Ahora:", better: "Mejor", same: "Igual", worse: "Peor", skip: "Ahora no", solved: "Quédate con este cambio: {s}.", solved2: "Si el problema vuelve solo en un programa, la causa es la mezcla de ese programa.", over: "Ningún paso reversible lo ha resuelto.", over2: "La causa probable es la grabación, una avería o la propia sala. Si un altavoz sigue mudo o cruje tras cruzar los cables, llévalo a revisar. Si te cuesta entender las voces en todas partes, también en persona, una revisión del oído vale más que cualquier altavoz.", undoW: "Deshazlo ahora: ", hist: "Lo que has probado",
    adv: "¿Qué configuración cabe en mi salón? De 2.0 a 7.1.4", advp: "El primer número cuenta los altavoces a la altura del oído; el segundo, el canal de graves; el tercero, los altavoces por encima de ti. En un receptor, «.2» suele indicar dos tomas de subwoofer, no dos canales de graves.", ear: "a la altura del oído", hgt: "altura", bas: "graves", limit: "Son reglas prácticas de colocación. Nadie puede predecir cómo suena tu sala con un formulario.",
    crossn: "Punto de partida para el corte: {hz} Hz (los altavoces declaran desde {from} Hz). Mide o escucha y ajusta. LFE es el canal de efectos del cine; la gestión de graves envía además al sub la parte baja de los otros canales.", verd: { ok: "Funciona.", cond: "Funciona si cuidas los puntos marcados abajo.", need: "Funciona cuando añadas la pieza que falta.", unk: "Aún no podemos confirmarlo: falta un dato.", no: "No lo conectes así." }, conf: "Verificado el {d}", cu: "escrito por ti", txt: "Texto de este resultado" }
}[L];
var ROUTES = ["build", "upgrade", "check", "fix", "compare"];
/* ---- small line drawings for the room questions (ours) ---- */
function pic(k) {
  var s = '<rect x="4" y="4" width="92" height="62" rx="4" fill="none" stroke="currentColor" stroke-width="2"/>', tv = '<rect x="34" y="8" width="32" height="4" fill="currentColor"/>', so = function (y) { return '<rect x="32" y="' + y + '" width="36" height="12" rx="4" fill="var(--ga)"/>'; }, sp = function (x, y) { return '<circle cx="' + x + '" cy="' + y + '" r="5" fill="none" stroke="var(--ga)" stroke-width="3"/>'; };
  var side = '<path d="M4 66V8h92v58" fill="none" stroke="currentColor" stroke-width="2"/>', per = '<circle cx="50" cy="42" r="6" fill="currentColor"/><path d="M40 62c0-12 20-12 20 0" fill="currentColor"/>';
  var m = { sofaWall: s + tv + so(53), sofaFree: s + tv + so(38), sidesBoth: s + tv + so(42) + sp(16, 46) + sp(84, 46), sidesOne: '<path d="M96 66H4V4h92" fill="none" stroke="currentColor" stroke-width="2"/><path d="M96 4v62" stroke="currentColor" stroke-dasharray="4 5" stroke-width="2"/>' + tv + so(42) + sp(16, 46), sidesNone: '<path d="M26 4h48v62H26z" fill="none" stroke="currentColor" stroke-width="2"/>' + tv + so(46), nbYes: s + '<path d="M50 4v62" stroke="currentColor" stroke-width="2"/><path d="M24 26v18M32 20v30M40 28v14" stroke="var(--ga)" stroke-width="4" stroke-linecap="round"/><circle cx="74" cy="30" r="6" fill="currentColor"/><path d="M64 52c0-12 20-12 20 0" fill="currentColor"/>', nbNo: '<path d="M20 34l30-24 30 24v30H20z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M40 40v12M50 36v20M60 40v12" stroke="var(--ga)" stroke-width="4" stroke-linecap="round"/>', ceilYes: side + '<path d="M28 8l8 8 8-8M56 8l8 8 8-8" fill="var(--ga)"/>' + per, ceilNo: side + '<path d="M40 14l20 14M60 14L40 28" stroke="currentColor" stroke-width="3"/>' + per, openYes: '<path d="M96 4H4v62h92" fill="none" stroke="currentColor" stroke-width="2"/><path d="M96 4v62" stroke="currentColor" stroke-dasharray="4 5" stroke-width="2"/>' + tv + so(44) + '<path d="M76 34h18m-6-6l6 6-6 6" fill="none" stroke="var(--ga)" stroke-width="3"/>', openNo: s + tv + so(44) };
  return m[k] ? '<svg viewBox="0 0 100 70" width="100" height="70" aria-hidden="true">' + m[k] + "</svg>" : k ? '<span class="em" aria-hidden="true">' + k + "</span>" : "";
}
function el(t, x, c) { var e = document.createElement(t); if (x != null) e.textContent = x; if (c) e.className = c; return e; }
function add(p) { for (var i = 1; i < arguments.length; i++) if (arguments[i]) p.appendChild(arguments[i]); return p; }
function btn(x, fn, c) { var b = el("button", x, c); b.type = "button"; b.onclick = fn; return b; }
function by(id) { for (var i = 0; i < C.items.length; i++) if (C.items[i].id === id) return C.items[i]; return null; }
function nm(p) { return p.custom ? p.model || U.cu : p.brand + " " + p.model; }
function money(v) { var s = Math.round(v).toLocaleString(L === "es" ? "es-ES" : "en-US"); return S.cur === "EUR" ? (L === "es" ? s + "\u00a0€" : "€" + s) : (L === "es" ? s + "\u00a0US$" : "$" + s); }
function dt(d) { var a = d.split("-"); return a[2] + "." + a[1] + "." + a[0]; }
function store(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem("ga_" + k) || "null"); localStorage.setItem("ga_" + k, JSON.stringify(v)); } catch (e) { return null; } }

/* ---- state <-> address ---- */
var KEYS = { goal: "g", use: "u", budget: "b", cur: "c", dist: "m", loud: "v", sofa: "so", sides: "si", nb: "nb", ceil: "ce", open: "op", center: "cs", want: "w", source: "s", what: "x", items: "i", tv: "t", box: "bx", amp2: "a2", spk: "sp", sub: "sb", a: "ma", b2: "mb", c3: "mc" };
var q0 = new URLSearchParams(location.search), S = { cur: L === "es" ? "EUR" : "USD", items: [] }, X = {}, own = store("own") || {}, route = FIXED || (ROUTES.indexOf(q0.get("r")) > -1 ? q0.get("r") : ""), shown = false, counted = {};
Object.keys(KEYS).forEach(function (k) { var v = q0.get(KEYS[k]); if (v == null || v.length > 400) return; if (k === "items") S.items = v.split("~").filter(function (x) { return /^[a-z0-9.-]+$/.test(x); }).slice(0, 8); else if (k === "budget" || k === "dist") { if (+v > 0) S[k] = +v; } else if (/^[A-Za-z0-9.-]+$/.test(v)) S[k] = v; });
if (S.cur !== "EUR" && S.cur !== "USD") S.cur = "USD";
function address(share) {
  var z = new URLSearchParams(); if (!FIXED || share) z.set("r", route);
  Object.keys(KEYS).forEach(function (k) { var v = S[k]; if (k === "items") v = (v || []).filter(function (x) { return !X[x]; }).join("~"); if (v && !X[v]) z.set(KEYS[k], v); });   // typed-in models and local prices stay on the device
  if (share) z.set("ref", "aud_share");
  return "?" + z;
}
function sync() { try { history.replaceState(null, "", address()); } catch (e) {} store("last_" + route, S); }
function get(id) { return id ? X[id] || by(id) : null; }
/* Counting without a person behind it: opening /ev/<lang>-<route>-<event> is one page view in Cloudflare's cookieless statistics. */
function count(ev) { var k = route + ev; if (counted[k] || navigator.globalPrivacyControl || navigator.webdriver || !/(^|\.)dealim\.net$/.test(location.hostname)) return; counted[k] = 1; var f = document.createElement("iframe"); f.src = "/ev/" + (/^miss-/.test(ev) ? ev : L + "-" + route + "-" + ev); f.title = ""; f.setAttribute("aria-hidden", "true"); f.tabIndex = -1; f.style.cssText = "position:absolute;width:1px;height:1px;border:0;opacity:0;pointer-events:none"; document.body.appendChild(f); setTimeout(function () { f.remove(); }, 9000); }

/* ---- form parts ---- */
function choice(k, dk) {
  var w = el("fieldset", null, "q"), g = el("div", null, "opt"); add(w, el("legend", U.q[k]), g);
  U.o[k].concat(dk ? [["", "", U.dk]] : []).forEach(function (o) { var b = btn("", function () { S[k] = o[0] || undefined; X["_" + k] = 1; paint(); changed(); }, o[1] && !/[^\x00-\x7f]/.test(o[1]) ? "pic" : ""); b.innerHTML = pic(o[1]); b.appendChild(el("span", o[2])); b.dataset.v = o[0]; g.appendChild(b); });
  function paint() { [].forEach.call(g.children, function (b) { b.setAttribute("aria-pressed", String((S[k] || "") === b.dataset.v && (!!S[k] || !!X["_" + k]))); }); } paint(); w.dataset.q = k; return w;
}
function num(k, lo, hi, step, vals, unit) {
  var w = el("fieldset", null, "q"), g = el("div", null, "opt"), i = el("input"); i.type = "number"; i.min = lo; i.max = hi; i.step = step; i.inputMode = "decimal"; i.setAttribute("aria-label", U.q[k]); i.value = S[k] || ""; w.dataset.q = k;
  function paint() { [].forEach.call(g.querySelectorAll("button"), function (b) { b.setAttribute("aria-pressed", String((S[k] || "") == b.dataset.v && (!!S[k] || !!X["_" + k]))); }); }
  vals.forEach(function (v) { var b = btn(k === "budget" ? money(v) : v + " " + (L === "es" ? "m" : "m"), function () { S[k] = v; i.value = v; paint(); changed(); }); b.dataset.v = v; g.appendChild(b); });
  if (k === "dist") { var d = btn(U.dk, function () { S[k] = undefined; X["_" + k] = 1; i.value = ""; paint(); changed(); }); d.dataset.v = ""; g.appendChild(d); }
  i.oninput = function () { var v = parseFloat(i.value); S[k] = v >= lo && v <= hi ? v : undefined; paint(); changed(); };
  var lab = el("label", null, "num"); add(lab, i, el("span", unit)); add(w, el("legend", U.q[k]), g); g.appendChild(lab);
  if (k === "budget") { var s = el("select"); s.setAttribute("aria-label", "currency"); [["USD", "US$"], ["EUR", "€"]].forEach(function (c) { var o = el("option", c[1]); o.value = c[0]; s.appendChild(o); }); s.value = S.cur; s.onchange = function () { S.cur = s.value; view(); }; lab.lastChild.remove(); lab.appendChild(s); }
  paint(); return w;
}
function typesOf(k) { return { tv: ["tv"], box: ["avr", "amp", "soundbar", "active", "streamer", "dac"], amp2: ["amp"], spk: ["speaker", "active"], sub: ["sub"], items: ["avr", "amp", "soundbar", "active", "speaker", "sub", "tv"], a: null, b2: null, c3: null }[k]; }
var nList = 0;
function model(k, label, done) {                    // text box with suggestions + "not listed"
  var w = el("fieldset", null, "q mod"), ts = typesOf(k), id = "gl" + (++nList), i = el("input"), dl = el("datalist"), msg = el("div", null, "chosen"); dl.id = id; i.type = "text"; i.setAttribute("list", id); i.placeholder = U.ph; i.autocomplete = "off"; i.setAttribute("aria-label", label); w.dataset.q = k;
  var first = (k === "b2" || k === "c3") && get(S.a); if (first) ts = [first.type];
  var pool = C.items.filter(function (p) { return p.status !== "quarantine" && (!ts || ts.indexOf(p.type) > -1); });
  pool.forEach(function (p) { var o = el("option"); o.value = nm(p); dl.appendChild(o); });
  function sel() { msg.textContent = ""; if (k === "items") return; var p = get(S[k]); if (p) { i.value = nm(p); add(msg, el("span", (p.src[0] ? fill(U.conf, { d: dt(p.src[0].d) }) : U.cu) + (p.old ? " · " + (L === "es" ? "modelo anterior" : "earlier model") : ""))); (p.not || []).forEach(function (n) { var z = by(n); if (z) msg.appendChild(el("span", (L === "es" ? "Ojo: no es el " : "Not the same as the ") + z.model, "warn")); }); add(msg, btn("× " + U.rm, function () { S[k] = undefined; i.value = ""; sel(); changed(true); })); } }
  i.onchange = i.oninput = function (e) { var v = i.value.trim().toLowerCase(), hit = pool.filter(function (p) { return nm(p).toLowerCase() === v; })[0]; if (!hit && e.type === "change" && v.length > 3) { var near = pool.filter(function (p) { return nm(p).toLowerCase().indexOf(v) > -1; }); if (near.length === 1) hit = near[0]; } if (!hit) return; if (k === "items") { if (S.items.indexOf(hit.id) < 0) S.items.push(hit.id); i.value = ""; done && done(); } else { S[k] = hit.id; sel(); if (k === "a") return view(); } changed(true); };
  var ot = el("details", null, "nl"), g = el("div", null, "man"), ty = el("select"), typ = (ts || ["speaker", "amp", "avr", "sub", "soundbar"]).filter(function (t) { return t !== "tv"; }), TN = L === "es" ? { avr: "Receptor AV", amp: "Amplificador", soundbar: "Barra de sonido", active: "Altavoces activos", speaker: "Altavoces", sub: "Subwoofer", streamer: "Reproductor en red", dac: "DAC" } : { avr: "AV receiver", amp: "Amplifier", soundbar: "Soundbar", active: "Active speakers", speaker: "Speakers", sub: "Subwoofer", streamer: "Streamer", dac: "DAC" };
  if (typ.length) {
    typ.forEach(function (t) { var o = el("option", TN[t]); o.value = t; ty.appendChild(o); }); add(ot, el("summary", U.nl), el("p", U.nl2), g);
    var inp = {}, chk = {}, fs = {}; ty.setAttribute("aria-label", "type"); g.appendChild(ty);
    [["sens", U.ns, 70, 110], ["z", U.nz, 2, 16], ["w", U.nw, 1, 2000]].forEach(function (a) { var l = el("label", a[1]), z = el("input"); z.type = "number"; z.min = a[2]; z.max = a[3]; z.step = "any"; inp[a[0]] = z; fs[a[0]] = l; add(l, z); g.appendChild(l); });
    var box = el("div", null, "chk"); add(box, el("b", U.ni)); ["earc", "arc", "optical", "line", "phono", "usb", "bt"].forEach(function (x) { var l = el("label"), z = el("input"); z.type = "checkbox"; chk[x] = z; add(l, z, document.createTextNode(" " + T.io[x])); box.appendChild(l); }); g.appendChild(box);
    var fit = function () { var t = ty.value; fs.sens.hidden = fs.z.hidden = t !== "speaker"; fs.w.hidden = !/avr|amp|sub/.test(t); box.hidden = t === "speaker" || t === "sub"; }; ty.onchange = fit; fit();
    var bl = el("label", U.br), bs = el("select"); [""].concat(CFG.miss || []).forEach(function (b) { var o = el("option", b || "—"); o.value = b.toLowerCase().replace(/[^a-z0-9]+/g, "-"); bs.appendChild(o); }); add(bl, bs); g.appendChild(bl);
    g.appendChild(btn(U.add, function () { var d = { name: TN[ty.value] + " (" + U.cu + ")", inputs: Object.keys(chk).filter(function (x) { return chk[x].checked; }) }; ["sens", "z", "w"].forEach(function (x) { if (!fs[x].hidden && inp[x].value) d[x] = +inp[x].value; }); var p = E.custom(ty.value, d); p.id = "x-" + ty.value + "-" + (Object.keys(X).length + 1); X[p.id] = p; if (k === "items") S.items.push(p.id); else S[k] = p.id; if (bs.value) count("miss-" + bs.value); ot.open = false; if (k === "items") done && done(); else sel(); if (k === "a") return view(); changed(true); }, "sec"));
  }
  add(w, el("legend", label), i, dl, msg, typ.length ? ot : null); sel(); return w;
}

/* ---- results ---- */
function badge(l) { return el("span", T.lv[l], "bdg " + l); }
var NOTE = L === "es" ? "Nota" : "Note";
function say(x, who) {
  var d = Object.assign({}, x.data), p = d.values ? d.values.join(" / ") : "";
  if (d.values) d.values = p; if (d.z || d.zm) { d.z = d.z ? d.z + " Ω" : ""; d.zm = d.zm ? (d.z ? ", " : "") + (L === "es" ? "mínimo " : "minimum ") + d.zm + " Ω" : ""; }
  if (d.who != null && who) d.who = who[d.who]; if (d.arc != null && x.code === "tv_check") { d.arc = d.arc ? "HDMI " + d.arc : ""; d.opt = d.opt ? (d.arc ? (L === "es" ? "y óptico" : "and optical") : L === "es" ? "cable óptico" : "optical") : ""; }
  if (L === "es") ["d", "db", "x", "dist", "slo", "shi"].forEach(function (k) { if (typeof d[k] === "number") d[k] = String(d[k]).replace(".", ","); });
  return fill(T.code[x.code] || x.code, d);
}
function srcLink(s) { if (!s) return null; var a = el("a", " " + U.src + " ↗", "sl"); a.href = s.u; a.target = "_blank"; a.rel = "noopener nofollow"; a.title = s.u.split("/")[2] + ", " + dt(s.d); return a; }
function finds(list, who) { var u = el("ul", null, "fi"); list.forEach(function (x) { var li = el("li", null, x.level); add(li, who || x.code === "sens_conflict" || x.code === "hy_preout_trap" ? el("span", NOTE, "bdg") : badge(x.level), document.createTextNode(" " + say(x, who)), srcLink(x.src)); u.appendChild(li); }); return u; }
function diagram(nodes) {                           // [{t, s}], edges between them
  var W = 400, n = nodes.length, h = 0, o = "", y = 8; nodes.forEach(function (d, i) { if (i) { o += '<path d="M60 ' + (y - 0) + 'v34" stroke="var(--ga)" stroke-width="4"/><path d="M52 ' + (y + 26) + 'l8 10 8-10z" fill="var(--ga)"/><text x="84" y="' + (y + 23) + '" class="c">' + esc(d.via || "") + "</text>"; y += 38; } o += '<rect x="4" y="' + y + '" width="' + (W - 8) + '" height="54" rx="12" class="n"/><text x="22" y="' + (y + 24) + '" class="t">' + esc(cut(d.t, 38)) + '</text><text x="22" y="' + (y + 43) + '" class="s">' + esc(cut(d.s || "", 52)) + "</text>"; y += 56; }); h = y + 6;
  var w = el("div", null, "dia"); w.innerHTML = '<svg viewBox="0 0 ' + W + " " + h + '" role="img" aria-label="' + esc(nodes.map(function (d) { return d.t; }).join(" → ")) + '">' + o + "</svg>"; return w;
}
function cut(s, n) { return s.length > n ? s.slice(0, n - 1) + "…" : s; }
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
function pcell(p) {                                 // price with a box for the local price
  var x = E.price(p, S.cur, own, CFG.fx), w = el("span", null, "pr"), i = el("input"); w.appendChild(el("b", x.v == null ? U.miss : money(x.v)));
  if (x.kind === "est") w.appendChild(el("small", " " + U.est)); if (x.kind === "local") w.appendChild(el("small", " " + U.price.toLowerCase()));
  i.type = "number"; i.min = 1; i.placeholder = U.price; i.setAttribute("aria-label", U.price + ": " + nm(p)); i.value = own[p.id] || ""; i.onchange = function () { if (+i.value > 0) own[p.id] = +i.value; else delete own[p.id]; store("own", own); result(true); }; w.appendChild(i); return w;
}
function tools(title, lines) {
  var w = el("div", null, "tl"), txt = title + "\n\n" + lines.join("\n");
  function copy(b, t) { function ok() { var o = b.dataset.o || (b.dataset.o = b.textContent); b.textContent = U.copied; setTimeout(function () { b.textContent = o; }, 1600); } if (navigator.clipboard) navigator.clipboard.writeText(t).then(ok, function () { ta.focus(); ta.select(); }); else { ta.value = t; ta.focus(); ta.select(); } }
  var b1 = btn(U.copy, function () { copy(b1, ta.value); count("share"); }), b2 = btn(U.share, function () { copy(b2, location.origin + "/" + L + "/audio-setup" + address(true)); count("share"); }), b3 = btn(U.img, function () { image(title, lines); count("share"); });
  var de = el("details"), ta = el("textarea"); ta.value = txt; ta.rows = 8; ta.setAttribute("aria-label", U.txt); add(de, el("summary", U.txt), ta); return add(w, b1, b2, b3, de);
}
function image(title, lines) {                      // clean card: no logo, no address
  var c = document.createElement("canvas"), g = c.getContext("2d"), W = 1080, y, rows = [], F = "Rubik,Arial,sans-serif"; c.width = W;
  function wrap(t, f, w) { g.font = f; var o = [], l = ""; t.split(" ").forEach(function (a) { if (g.measureText(l + " " + a).width > w && l) { o.push(l); l = a; } else l = l ? l + " " + a : a; }); if (l) o.push(l); return o; }
  wrap(title, "800 52px " + F, W - 120).forEach(function (t) { rows.push([t, "800 52px " + F, 64, "#fff"]); }); rows.push(["", "", 24]);
  lines.forEach(function (x) { wrap(x, "400 32px " + F, W - 120).forEach(function (t) { rows.push([t, "400 32px " + F, 44, "#e7f1f0"]); }); rows.push(["", "", 12]); });
  c.height = Math.min(4000, rows.reduce(function (a, r) { return a + r[2]; }, 130)); var b = g.createLinearGradient(0, 0, W, c.height); b.addColorStop(0, "#0d1b2a"); b.addColorStop(1, "#14766b"); g.fillStyle = b; g.fillRect(0, 0, W, c.height); y = 60;
  rows.forEach(function (r) { y += r[2]; if (r[0]) { g.font = r[1]; g.fillStyle = r[3]; g.fillText(r[0], 60, y); } });
  c.toBlob(function (z) { var a = el("a"); a.href = URL.createObjectURL(z); a.download = "audio-" + route + ".png"; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000); }, "image/png");
}
function card(title, sub) { var s = el("section", null, "box res"); if (title) add(s, el("h3", title)); if (sub) add(s, el("p", sub, "sub")); return s; }
var out;
function result(keep) {
  if (!shown && !keep) return; out.textContent = ""; sync(); var r = { build: rBuild, upgrade: rUpgrade, check: rCheck, fix: rFix, compare: rCompare }[route]();
  if (r) { add(out, tools(r.title, r.lines)); count("done"); }
}
function parts(ps) { var m = [], c = {}; ps.forEach(function (p) { if (c[p.id]) c[p.id].n++; else m.push(c[p.id] = { p: p, n: 1 }); }); return m; }
function rBuild() {
  var r = E.build(C, Object.assign({ own: own, fx: CFG.fx }, S)), lines = [], est = false;
  if (!r.picks.length) { var b = card(U.none); if (r.cheapest) add(b, el("p", fill(U.none2, { p: nm(r.cheapest.p), v: money(r.cheapest.v) }))); var u = el("ul"); ["fr_speech", "fr_angle", "fr_triangle"].forEach(function (k) { u.appendChild(el("li", T.free[k])); }); add(b, u); if (r.cheapest) add(b, el("p", U.price + ":"), pcell(r.cheapest.p)); out.appendChild(b); return { title: U.none, lines: [T.free.fr_speech, T.free.fr_angle] }; }
  r.picks.forEach(function (x, k) {
    var s = card((k + 1) + ". " + (x.saver ? U.saver + ": " : "") + T.kind[x.kind] + (x.layout ? " · " + x.layout : "")), tb = el("div", null, "pts"), ps = parts(x.parts), v = E.worst(x.notes.filter(function (n) { return n.level; })); add(s, badge(v));
    ps.forEach(function (o) { var ro = el("div", null, "row"), pr = E.price(o.p, S.cur, own, CFG.fx).v, pc = Math.round(pr * o.n / x.total * 100); var l = el("div"); add(l, el("b", nm(o.p) + (o.n > 1 ? " ×" + o.n : "")), el("small", (o.p.type === "speaker" && E.needs(o.p) === 2 ? U.perp + (o.n > 1 ? " ×" + o.n : "") : "")), srcLink(o.p.src[0])); var bar = el("i"); bar.style.width = pc + "%"; add(l, bar); add(ro, l, pcell(o.p)); tb.appendChild(ro); }); add(s, tb);
    add(s, el("p", U.total + ": " + money(x.total) + (x.est ? " (" + U.est + ")" : ""), "tot"));
    var w = el("p"); add(w, el("b", U.bn + ": "), document.createTextNode(T.kindWhy[x.kind])); var c = el("p"); add(c, el("b", U.bc + ": "), document.createTextNode(T.kindCon[x.kind])); add(s, w, c);
    var fs = x.notes.filter(function (n) { return n.code; }); if (fs.length) add(s, finds(fs));
    add(s, wire(x)); out.appendChild(s); est = est || x.est; lines.push((k + 1) + ". " + T.kind[x.kind] + ": " + ps.map(function (o) { return nm(o.p) + (o.n > 1 ? " ×" + o.n : ""); }).join(" + ") + " = " + money(x.total) + (x.est ? " (" + U.est + ")" : ""), "   " + T.kindCon[x.kind]);
  });
  var ds = {}; r.picks.forEach(function (x) { x.parts.forEach(function (p) { var z = E.price(p, S.cur, own, CFG.fx); if (z.d) ds[z.m + "|" + z.d] = 1; }); }); var ks = Object.keys(ds).sort();
  out.appendChild(el("p", U.cab + " " + fill(U.pnote, { m: ks.map(function (k) { return k.split("|")[0]; }).filter(function (k, i, a) { return a.indexOf(k) === i; }).join(", "), d: dt(ks.length ? ks[0].split("|")[1] : CFG.d), e: est ? U.enote : "" }), "note")); out.appendChild(layouts());
  lines.push("", U.cab); return { title: U.t.build + (S.budget ? ": " + money(S.budget) : ""), lines: lines };
}
function wire(x) {                                  // connection drawing of a package
  var p = x.parts, tv = { t: "TV", s: "" }, f = p[0], c = E.tvTo({ f: {}, type: "tv", src: [] }, f), arc = E.has(f, "inputs", "earc") ? "HDMI eARC" : E.has(f, "inputs", "arc") ? "HDMI ARC" : E.has(f, "inputs", "optical") ? T.io.optical : null, n = [];
  if (S.use === "music" || S.goal === "music" && !arc) n.push({ t: L === "es" ? "Tu reproductor" : "Your player", s: "" }); else n.push(tv);
  if (!arc && n[0] === tv) n.push({ t: "DAC", s: L === "es" ? "entrada óptica, salida RCA" : "optical in, RCA out", via: T.io.optical });
  n.push({ t: nm(f), s: T.kind[x.kind], via: arc && n[0] === tv ? arc : "RCA" });
  if (p.length > 1) n.push({ t: parts(p.slice(1).filter(function (z) { return z.type === "speaker"; })).map(function (o) { return nm(o.p); }).join(" + "), s: p.some(function (z) { return z.type === "sub"; }) ? "+ " + nm(p.filter(function (z) { return z.type === "sub"; })[0]) + " (RCA, LFE)" : "", via: L === "es" ? "cable de altavoz" : "speaker cable" });
  return diagram(n);
}
function layouts() {
  var d = el("details", null, "box adv"); add(d, el("summary", U.adv), el("p", U.advp)); var t = el("div", null, "lays"), bx = get(S.box) || S.items.map(get).filter(function (p) { return p && p.type === "avr"; })[0];
  E.place(S).forEach(function (x) { var c = el("div", null, "ly"), h = el("div"); h.innerHTML = plan(x.l); var b = el("div"); add(b, el("b", x.id), badge(x.level), el("p", T.lay[x.id])); x.why.forEach(function (w) { b.appendChild(el("small", "• " + T.why[w])); }); if (bx && bx.type === "avr") E.avrLayout(bx, x.id).findings.forEach(function (z) { b.appendChild(el("small", "• " + nm(bx) + ": " + say(z))); }); add(c, h, b); t.appendChild(c); });
  add(d, t, el("p", U.limit, "note")); return d;
}
function plan(l) {                                  // top view: ear level, height, bass
  var o = '<rect x="2" y="2" width="116" height="116" rx="8" fill="none" stroke="currentColor" opacity=".5"/><rect x="42" y="8" width="36" height="4" fill="currentColor"/><rect x="42" y="66" width="36" height="14" rx="5" fill="currentColor" opacity=".35"/>', e = [[26, 16], [94, 16]], P = function (a) { return '<circle cx="' + a[0] + '" cy="' + a[1] + '" r="6" fill="var(--ga)"/>'; };
  if (l.ear > 2) e.push([60, 18]); if (l.ear >= 5) e.push([12, 74], [108, 74]); if (l.ear >= 7) e.push([32, 108], [88, 108]); if (l.ear >= 9) e.push([12, 42], [108, 42]); o += e.map(P).join("");
  if (l.w) o += '<rect x="102" y="12" width="12" height="12" rx="2" fill="none" stroke="var(--ga)" stroke-width="3"/>'; var h = l.h === 4 ? [[38, 44], [82, 44], [38, 92], [82, 92]] : l.h ? [[38, 52], [82, 52]] : []; o += h.map(function (a) { return '<path d="M' + (a[0] - 6) + " " + (a[1] - 5) + 'h12l-6 10z" fill="none" stroke="currentColor" stroke-width="2"/>'; }).join("");
  return '<svg viewBox="0 0 120 120" width="110" height="110" role="img" aria-label="' + l.id + ": " + l.ear + " " + U.ear + ", " + l.w + " " + U.bas + ", " + l.h + " " + U.hgt + '">' + o + "</svg>";
}
function rUpgrade() {
  var it = S.items.map(get).filter(Boolean); if (!it.length) { out.appendChild(card(U.nomodel)); return null; } if (!S.want) S.want = "clear";
  var r = E.upgrade(Object.assign({}, S, { goal: S.want, items: it })), s = card(U.now), lines = [];
  add(s, el("h4", U.freeh)); var ol = el("ol"); r.free.forEach(function (k) { ol.appendChild(el("li", T.free[k])); }); add(s, ol, el("h4", U.nb), el("p", T.next[r.next], "tot")); out.appendChild(s); if (S.want === "surround") out.appendChild(layouts());
  var k = card(U.keep), u = el("ul"); r.keep.forEach(function (x) { var li = el("li"); add(li, el("b", nm(x.p) + ": "), document.createTextNode(T.keep[x.code]), srcLink(x.p.src[0])); u.appendChild(li); }); add(k, u); out.appendChild(k);
  if (r.limits.length) { var m = card(U.lim); add(m, finds(r.limits)); out.appendChild(m); } if (r.eq) { var e = card(U.eqh); r.eq.forEach(function (x) { add(e, el("p", x + ". " + (T.eq[x] || ""))); }); out.appendChild(e); }
  lines.push(U.freeh + ":"); r.free.forEach(function (x) { lines.push("• " + T.free[x]); }); lines.push("", U.nb + ": " + T.next[r.next], "", U.keep + ": " + it.map(nm).join(", ")); return { title: U.t.upgrade, lines: lines };
}
function rCheck() {
  var bx = get(S.box); if (!bx) { out.appendChild(card(U.nomodel)); return null; }
  var r = E.check(Object.assign({}, S, { source: S.source || "tv", src: get(S.tv), box: bx, spk: get(S.spk), sub: get(S.sub), amp2: get(S.amp2) })), s = card(U.verd[r.verdict]), so = U.o.source.filter(function (o) { return o[0] === (S.source || "tv"); })[0][2], n = [{ t: get(S.tv) ? nm(get(S.tv)) : so, s: "" }], lines = [U.verd[r.verdict]]; add(s, badge(r.verdict));
  var via = { tv_earc: "HDMI eARC", tv_arc: "HDMI ARC", tv_opt: T.io.optical, tv_opt_adapter: T.io.optical, tt_phono: "RCA + " + (L === "es" ? "tierra" : "ground"), tt_line: "RCA", pc_usb: "USB", ph_bt: "Bluetooth", ph_net: "Wi-Fi", line_ok: "RCA" }, a = r.steps[0] && r.steps[0].r.findings[0];
  if (a && (a.code === "tv_need_dac" || a.code === "pc_need_dac")) n.push({ t: "DAC", s: "", via: a.code === "tv_need_dac" ? T.io.optical : "USB" }); if (a && a.code === "tt_need_pre") n.push({ t: L === "es" ? "Previo de phono" : "Phono preamp", s: "", via: "RCA" });
  n.push({ t: nm(bx), s: "", via: a ? via[a.code] || (/need/.test(a.code) ? "RCA" : "?") : "" }); if (get(S.amp2)) n.push({ t: nm(get(S.amp2)), s: "", via: "RCA, FRONT L/R PRE OUT → LINE IN" }); if (get(S.spk)) n.push({ t: nm(get(S.spk)), s: "", via: get(S.spk).type === "active" ? "✕" : L === "es" ? "cable de altavoz" : "speaker cable" }); if (get(S.sub)) n.push({ t: nm(get(S.sub)), s: L === "es" ? "desde " + nm(bx) : "from " + nm(bx), via: r.steps[r.steps.length - 1].r.findings[0].code === "sub_high" ? T.io.speaker : "RCA" });
  add(s, diagram(n)); out.appendChild(s);
  r.steps.forEach(function (x) { var c = card((x.k === "tv" || x.k === "tt" || x.k === "pc" || x.k === "line" ? n[0].t : nm(x.a)) + " → " + nm(x.b)); add(c, finds(x.r.findings)); out.appendChild(c); x.r.findings.forEach(function (z) { lines.push("• " + T.lv[z.level] + ": " + say(z)); }); });
  if (r.cross) { var z = card("Crossover"); var ct = fill(U.crossn, r.cross); add(z, el("p", ct)); out.appendChild(z); lines.push("• " + ct); } if (bx.type === "avr") { out.appendChild(layouts()); (E.val(bx, "eq") || []).forEach(function (e) { var c = card(e); add(c, el("p", T.eq[e] || "")); out.appendChild(c); }); }
  return { title: n.map(function (d) { return d.t; }).join(" → "), lines: lines };
}
function rCompare() {
  var it = [S.a, S.b2, S.c3].map(get).filter(Boolean); if (it.length < 2) { out.appendChild(card(U.pick2)); return null; }
  var r = E.compare(it, { cur: S.cur, own: own, fx: CFG.fx }), lines = [], who = it.map(nm), s = card(U.prac); if (!r.same) { add(s, finds(r.notes)); out.appendChild(s); return null; }
  add(s, r.notes.length ? finds(r.notes, who) : el("p", T.lv.unk)); out.appendChild(s); var g = card(U.gaph); if (r.gap) { add(g, el("p", fill(T.gap[r.gap.code], { pct: r.gap.pct, v: money(r.gap.v), gains: r.gap.gains }), "tot")); lines.push(U.gaph + " " + fill(T.gap[r.gap.code], { pct: r.gap.pct, v: money(r.gap.v), gains: r.gap.gains })); } else add(g, el("p", U.nogap)); it.forEach(function (p) { var ro = el("div", null, "row"); add(ro, el("b", nm(p)), pcell(p)); g.appendChild(ro); }); out.appendChild(g);
  var t = card(U.tbl), w = el("div", null, "scr"), tb = el("table"), hr = el("tr"); hr.appendChild(el("th", "")); it.forEach(function (p) { var th = el("th", nm(p)); add(th, srcLink(p.src[0])); hr.appendChild(th); }); tb.appendChild(hr);
  r.rows.forEach(function (x) { if (!x.v.some(Boolean)) return; var tr = el("tr"); tr.appendChild(el("th", T.f[x.k])); x.v.forEach(function (v) { var td = el("td", v ? show(x.k, v) : "—"); if (v && v.c) td.appendChild(el("small", v.c)); (v && v.alt || []).forEach(function (a) { td.appendChild(el("small", show(x.k, a) + ": " + a.c)); }); tr.appendChild(td); }); tb.appendChild(tr); }); add(w, tb); add(t, w);
  if (r.missing.length) add(t, el("p", U.mis + ": " + r.missing.filter(function (m) { return r.rows.some(function (x) { return x.k === m.k; }); }).map(function (m) { return who[m.i] + ", " + T.f[m.k].toLowerCase(); }).join("; "), "note")); out.appendChild(t);
  r.notes.forEach(function (n) { lines.unshift("• " + say(n, who)); }); return { title: who.join(" / "), lines: lines };
}
function show(k, x) { var v = x.v; if (k === "fr") return v[0] + (v[1] ? "–" + v[1] : "") + " Hz"; if (k === "ampw") return v[0] + "–" + v[1] + " W"; if (Array.isArray(v)) return v.map(function (z) { return T.io[z] || z; }).join(", "); return v + (x.u ? " " + (x.u === "ohm" ? "Ω" : x.u) : ""); }
function rFix() {
  if (!S.what) { return null; } var all = store("fix") || {}, h = all[S.what] || {}, r = E.fix(S.what, h), s, done = r.done.map(function (k) { return "• " + T.fix[k][0] + ": " + U[h[k]]; });
  function set(v) { h[r.step] = v; all[S.what] = h; store("fix", all); if (v === "better") count("better"); if (v === "worse") X.undo = r.step; else X.undo = null; result(true); }
  if (X.undo) { var u = card(U.undoW + T.fix[X.undo][2]); u.classList.add("warnb"); out.appendChild(u); }
  if (r.step) { s = card(fill(U.step, { n: r.n, o: r.of }) + ": " + T.fix[r.step][0]); add(s, el("p", T.fix[r.step][1]), el("p", U.did)); var g = el("div", null, "opt"); ["better", "same", "worse", "skip"].forEach(function (v) { g.appendChild(btn(U[v], function () { set(v); }, v)); }); add(s, g, el("p", U.undo + ": " + T.fix[r.step][2], "note")); out.appendChild(s); }
  else if (r.solved) { s = card(fill(U.solved, { s: T.fix[r.solved][0].toLowerCase() })); add(s, el("p", U.solved2)); out.appendChild(s); } else { s = card(U.over); add(s, el("p", U.over2)); out.appendChild(s); }
  if (done.length) { var d = card(U.hist); done.forEach(function (x) { d.appendChild(el("p", x)); }); add(d, btn(U.again, function () { delete all[S.what]; store("fix", all); X.undo = null; result(true); }, "sec")); out.appendChild(d); }
  return r.step && !done.length ? { title: T.fix[r.step][0], lines: [T.fix[r.step][1], U.undo + ": " + T.fix[r.step][2]] } : { title: U.t.fix + ": " + U.o.what.filter(function (o) { return o[0] === S.what; })[0][2], lines: done };
}

/* ---- screens ---- */
var tm = 0;
function changed(now) { count("start"); if (route === "fix" && S.what) shown = true; if (!shown) return sync(); clearTimeout(tm); tm = setTimeout(function () { result(); }, now ? 0 : 250); }
function go() { shown = true; result(); out.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" }); }
function view() {
  root.textContent = ""; out = el("div", null, "out"); out.setAttribute("aria-live", "polite");
  if (!FIXED) { var tabs = el("div", null, "tabs5"); ROUTES.forEach(function (r) { var b = btn("", function () { route = r; shown = false; var o = store("last_" + r); if (o && !q0.get("r")) { S = Object.assign({ items: [] }, o); S.items = (S.items || []).filter(by); } view(); sync(); root.scrollIntoView({ block: "start" }); }); add(b, el("b", U.t[r]), el("small", U.s[r])); b.setAttribute("aria-pressed", String(r === route)); b.dataset.r = r; tabs.appendChild(b); }); root.appendChild(tabs); if (!route) return; }
  var f = el("section", null, "box fm"), more = el("details", null, "more"); more.appendChild(el("summary", U.more));
  if (FIXED) f.appendChild(el("p", U.s[route], "sub"));
  if (route === "build") { add(f, choice("goal"), num("budget", 30, 100000, 10, S.cur === "EUR" ? [250, 500, 1000, 2000] : [300, 600, 1200, 2500], ""), choice("sides", true), choice("sofa", true), num("dist", 1, 12, 0.1, [2, 3, 4], U.m), choice("nb", true)); add(more, choice("loud", true), choice("open", true), choice("ceil", true), choice("use", true)); f.appendChild(more); }
  if (route === "upgrade") { var lst = el("div", null, "chosen"), draw = function () { lst.textContent = ""; S.items.forEach(function (i, k) { var p = get(i); if (p) lst.appendChild(btn(nm(p) + " ×", function () { S.items.splice(k, 1); draw(); changed(true); })); }); }; add(f, choice("want"), model("items", U.q.have, draw), lst, num("dist", 1, 12, 0.1, [2, 3, 4], U.m), choice("nb", true)); add(more, choice("sides", true), choice("sofa", true), choice("center", true), choice("loud", true), choice("ceil", true)); f.appendChild(more); draw(); }
  if (route === "check") { add(f, choice("source"), model("box", U.q.box), model("spk", U.q.spk), model("sub", U.q.sub)); add(more, model("tv", U.q.tvm), model("amp2", U.q.amp2), num("dist", 1, 12, 0.1, [2, 3, 4], U.m), choice("loud", true), choice("sides", true), choice("sofa", true), choice("ceil", true)); f.appendChild(more); if (S.amp2 || S.tv) more.open = true; }
  if (route === "fix") add(f, choice("what"));
  if (route === "compare") add(f, model("a", U.q.a), model("b2", U.q.b), model("c3", U.q.c));
  if (route !== "fix") f.appendChild(btn(U.go, go, "go")); add(root, f, out); if (shown) result();
}
var filled = Object.keys(KEYS).some(function (k) { return k !== "cur" && q0.get(KEYS[k]) != null; });
fetch(CFG.data || "/gear/catalog.json").then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (c) {
  C = c; if (route && filled) { shown = true; if (q0.get("ref") === "aud_share") count("shared"); } else if (FIXED) { var o = store("last_" + route); if (o) { S = Object.assign({ items: [] }, o); S.items = (S.items || []).filter(by); ["box", "spk", "sub", "tv", "amp2", "a", "b2", "c3"].forEach(function (k) { if (S[k] && !by(S[k])) delete S[k]; }); } }
  view(); root.dataset.ready = "1"; window.__gear = { S: S, count: count };
}).catch(function () { root.textContent = L === "es" ? "No se ha podido cargar la herramienta. Recarga la página; la respuesta de abajo no la necesita." : "The tool could not load. Reload the page; the answer below works without it."; });
})();
