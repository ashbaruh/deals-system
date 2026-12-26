// dealim scheduler + "paste a link" bot. Secrets: GH_TOKEN; CHECK_BOT_TOKEN (the check bot); ADMITAD_CLIENT_ID + ADMITAD_B64 (API, scope aliexpress_commission). KV binding CHECK_KV: chat -> {lang, source} for 30 days.
// Crons: "5 7,12,17,22 * * *" UTC = 4 deals runs a day (since 28.11); "*/15 * * * *" = community bot (since 21.12). Live only on request.
// Private daily deals (26.12): "private daily deals" section, same cron. Discord app (25.12): slash commands over HTTP, no gateway, reads no messages. One secret: DISCORD_BOT_TOKEN. GET /dc/setup registers everything. Details at the "Discord" section below.
// Bot: Telegram webhook POST /tg/check (secret header). GET /tg/check/setup points the webhook here. Buy links only with a known commission (CLAUDE.md).
const dispatch = (env, wf, inputs) => fetch("https://api.github.com/repos/ashbaruh/deals-system/actions/workflows/" + wf + "/dispatches", { method: "POST", headers: { Authorization: "Bearer " + env.GH_TOKEN, Accept: "application/vnd.github+json", "User-Agent": "dealim-scheduler" }, body: JSON.stringify({ ref: "main", inputs: inputs }) }).then(r => console.log(wf, r.status));

const TX = {
  es: { start: "👋 Pega aquí un enlace de AliExpress (también los de la app) y te digo el precio que hemos visto, el cupón que encaja y te doy un enlace para comprarlo.\n\nTambién en cualquier chat: escribe @{bot} y pega el enlace.", seen: "Precio visto el {d}: {p}", was: " (antes {o}, -{x}%)", cup: "🎟️ Cupón: {c} ({off} de descuento desde {min}). Copia el código al pagar.", cupn: "🎟️ Este producto no llega a ningún cupón por sí solo. Calcula tu cesta: dealim.net/es/coupons?ref=chk", ok: "✅ Este producto está en el programa de afiliados, pero aún no tenemos su historial de precio.", buy: "🛒 Ver en AliExpress", aff: "Enlace de afiliado: dealim.net puede ganar una comisión, sin coste extra para ti. El precio puede cambiar.", no: "No puedo verificar este producto, así que no te doy enlace. Ofertas revisadas: dealim.net/es/?ref=chk", bad: "Envíame un enlace de producto de AliExpress (aliexpress.com/item/... o a.aliexpress.com/...).", more: "Más ofertas", share: "📤 Compartir en un chat", try: "🔎 Comprobar otro producto" },
  en: { start: "👋 Paste an AliExpress link here (app share links too) and I'll tell you the price we've seen, the coupon that fits and give you a link to buy it.\n\nWorks in any chat too: type @{bot} and paste the link.", seen: "Price seen on {d}: {p}", was: " (was {o}, -{x}%)", cup: "🎟️ Coupon: {c} ({off} off from {min}). Enter it at checkout.", cupn: "🎟️ This item alone doesn't reach a coupon. Check your cart: dealim.net/en/?ref=chk", ok: "✅ This item is in the affiliate program, but we don't have its price history yet.", buy: "🛒 View on AliExpress", aff: "Affiliate link: dealim.net may earn a commission, at no extra cost to you. Prices can change.", no: "I can't verify this product, so I won't give you a link. Checked deals: dealim.net/en/?ref=chk", bad: "Send me an AliExpress product link (aliexpress.com/item/... or a.aliexpress.com/...).", more: "More deals", share: "📤 Share in a chat", try: "🔎 Check another product" },
  he: { start: "👋 הדביקו כאן קישור מאליאקספרס (גם מהאפליקציה) ואגיד לכם באיזה מחיר ראינו אותו, איזה קופון מתאים, ואתן קישור לקנייה.\n\nעובד גם בכל צ'אט: כותבים @{bot} ומדביקים את הקישור.", seen: "מחיר שראינו ב-{d}: {p}", was: " (במקום {o}, -{x}%)", cup: "🎟️ קופון: {c} ({off} הנחה מעל {min}). מזינים בקופה.", cupn: "🎟️ המוצר לבד לא מגיע לאף קופון. מחשבון לסל: dealim.net/he/coupons?ref=chk", ok: "✅ המוצר בתוכנית השותפים, אבל עוד אין לנו היסטוריית מחיר שלו.", buy: "🛒 לאליאקספרס", aff: "קישור שותפים: dealim.net עשוי לקבל עמלה, בלי עלות נוספת לכם. המחיר יכול להשתנות.", no: "אני לא יכול לוודא את המוצר הזה, ולכן לא אתן קישור. דילים שנבדקו: dealim.net/he/?ref=chk", bad: "שלחו לי קישור למוצר באליאקספרס (aliexpress.com/item/... או a.aliexpress.com/...).", more: "עוד דילים", share: "📤 לשתף בצ'אט", try: "🔎 לבדוק מוצר אחר" },
  pt: { seen: "Preço visto em {d}: {p}", was: " (antes {o}, -{x}%)", cup: "🎟️ Cupom: {c} ({off} de desconto a partir de {min}). Digite no pagamento.", cupn: "🎟️ Este produto sozinho não atinge nenhum cupom.", ok: "✅ Este produto está no programa de afiliados, mas ainda não temos o histórico de preço.", buy: "🛒 Ver no AliExpress", aff: "Link de afiliado: dealim.net pode ganhar uma comissão, sem custo extra para você. O preço pode mudar e não inclui impostos de importação.", no: "Não consigo verificar este produto, então não dou link. Ofertas verificadas: dealim.net/en/?ref=chk", bad: "Envie um link de produto do AliExpress (aliexpress.com/item/... ou a.aliexpress.com/...).", more: "Mais ofertas" },
};
const lng = u => { const c = ((u && u.language_code) || "").slice(0, 2); return c === "es" ? "es" : (c === "he" || c === "iw") ? "he" : "en"; };
const fill = (s, d) => s.replace(/\{(\w+)\}/g, (_, k) => d[k] === undefined ? "" : d[k]);
const tg = (env, m, b) => fetch("https://api.telegram.org/bot" + env.CHECK_BOT_TOKEN + "/" + m, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(b) }).then(r => r.json());
async function hookSecret(env) { const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("dealim-check:" + env.CHECK_BOT_TOKEN)); return [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, "0")).join("").slice(0, 48); }

let DATA = null, DATA_T = 0, AT = null, AT_T = 0, ME = null;
async function data() { if (!DATA || Date.now() - DATA_T > 1800e3) { DATA = await fetch("https://dealim.net/check.json", { cf: { cacheTtl: 900 } }).then(r => r.json()); DATA_T = Date.now(); } return DATA; }
const ALI = /^([a-z0-9-]+\.)*aliexpress\.(com|us|ru)$/i;
const idOf = s => { const m = String(s).match(/(?:\/item\/(?:[^/?#]*\/)?|productIds?=|\/i\/)(\d{10,20})/); return m && m[1]; };
async function itemId(text) {
  const m = String(text).match(/https?:\/\/[^\s<>"]+/); if (!m) return null;
  let url = m[0];
  for (let i = 0; i < 4; i++) {
    let h; try { h = new URL(url).hostname; } catch (e) { return null; }
    if (!ALI.test(h)) return null;                          // AliExpress hosts only, checked before reading an id (22.12 QA)
    let dec = url; try { dec = decodeURIComponent(url); } catch (e) {}
    const id = idOf(dec); if (id) return id;
    let r; try { r = await fetch(url, { redirect: "manual", headers: { "User-Agent": "Mozilla/5.0" } }); } catch (e) { return null; }
    const loc = r.headers.get("location"); if (!loc) { const t = await r.text(); return idOf(t); }
    url = new URL(loc, url).toString();
  }
  return null;
}
async function apiRate(env, id) {          // Admitad: commission rate of any AliExpress product (needs the API secrets)
  if (!env.ADMITAD_CLIENT_ID || !env.ADMITAD_B64) return null;
  try {
    if (!AT || Date.now() > AT_T) {
      const r = await fetch("https://api.admitad.com/token/", { method: "POST", headers: { Authorization: "Basic " + env.ADMITAD_B64, "content-type": "application/x-www-form-urlencoded" }, body: "grant_type=client_credentials&client_id=" + encodeURIComponent(env.ADMITAD_CLIENT_ID) + "&scope=aliexpress_commission" }).then(r => r.json());
      if (!r.access_token) return null; AT = r.access_token; AT_T = Date.now() + ((r.expires_in || 3600) - 120) * 1000;
    }
    const r = await fetch("https://api.admitad.com/aliexpress/commission_rates/", { method: "POST", headers: { Authorization: "Bearer " + AT, "content-type": "application/json" }, body: JSON.stringify({ urls: ["https://aliexpress.com/item/" + id + ".html"] }) }).then(r => r.json());
    const x = (Array.isArray(r) ? r : (r.commission_rates || r.results || []))[0] || {};
    const v = Math.max(Number(x.commission_rate) || 0, Number(x.hot_commission_rate) || 0);
    return v > 0 ? { v: v, name: x.product_name || "" } : 0;
  } catch (e) { return null; }
}
async function answer(env, id, lang, src, chan) {          // chan: "bot" (Telegram, default) or "dc" (Discord). pt = English data, US dollars
  const D = await data(), t = TX[lang], p = id && D.p[id], dl = lang === "pt" ? "en" : lang, pre = chan === "dc" ? "dc" : "chk";
  const [sym, rate] = D.cur[dl];
  const money = usd => lang === "he" ? (usd * rate).toFixed(2) + " " + sym : sym + (usd * rate).toFixed(2);
  const link = D.base + "?ulp=" + encodeURIComponent("https://www.aliexpress.com/item/" + id + ".html") + "&subid=" + lang + "_" + (chan || "bot") + "_check&subid1=" + encodeURIComponent(src ? (pre + "_" + src).slice(0, 40) : pre);
  const kb = { inline_keyboard: [[{ text: t.buy, url: link }], [{ text: t.more, url: "https://dealim.net/" + dl + "/?ref=" + pre }]] };
  if (p) {
    let s = (p.t[dl] || p.t.en || p.t.es || p.t.he || "") + "\n\n" + fill(t.seen, { d: p.s.split("-").reverse().join("."), p: money(p.u) });
    if (p.o) s += fill(t.was, { o: money(p.o), x: Math.round((1 - p.u / p.o) * 100) });
    const val = p.u * (D.codes[dl][0] && D.codes[dl][0][3] === "€" ? D.cur.es[1] : 1);
    const ok = D.codes[dl].filter(c => val >= c[2]).sort((a, b) => b[1] - a[1])[0];
    const cs = (c, i) => (c[3] === "€" ? c[i] + " €" : "$" + c[i]);
    s += (ok ? "\n" + fill(t.cup, { c: ok[0], off: cs(ok, 1), min: cs(ok, 2) }) : (D.codes[dl].length ? "\n" + t.cupn : "")) + "\n\n" + t.aff;   // no coupon line when the language has no codes
    return { text: s, kb, title: p.t[dl] || p.t.en || "", ok: true };
  }
  const r = await apiRate(env, id);
  if (r && r.v > 0) { const nm = (r.name || "").slice(0, 90); return { text: (nm ? nm + "\n\n" : "") + t.ok + "\n\n" + t.aff, kb, title: nm || ("AliExpress " + id), ok: true }; }
  return { text: t.no, kb: null, title: "", ok: false };
}
// "Join the channel" button on every Telegram reply (Ash, 26.12). Named invite links ("bot"): Telegram counts the joins per link. Same links in config/settings.json tg_invites.
const CHAN = { he: ["✈️ להצטרף לערוץ הדילים", "https://t.me/+t0rWJH5FrRxkY2Q0"], es: ["✈️ Unirme al canal de ofertas", "https://t.me/+MHWtRN1QALBlMzg0"], en: ["✈️ Join the deals channel", "https://t.me/+KpPzeU9Ku8cwNzE8"] };
const chanRow = lang => [{ text: CHAN[lang][0], url: CHAN[lang][1] }];
const chanKb = (lang, on) => ({ inline_keyboard: on ? [chanRow(lang)] : [dayRow(lang), chanRow(lang)] });

// ---------------------------------------------------- private daily deals ----
// 1-2 deals a day in the private chat with @dilim_check_bot (Ash, 26.12): instant sign-up, no subscriber count to see. Deals: public/dc.json, same as Discord.
// Sign-up: button in every reply (callback "day"), or t.me/dilim_check_bot?start=<lang>_day[_<topic>][_<source>] from the site. State in CHECK_KV: pd:<chat>. /stop deletes it.
// Measured by subid <lang>_dm_<topic>, subid1 dm[_<source>] (a fixed source code, never an id). Number of subscribers: "private" in GET /tg/check/setup.
const PSLOT = { es: { 1: [15], 2: [15, 20] } };              // Madrid hours: 15:00 is morning in Latin America. Other languages: DSLOT
const PX = {
  he: { btn: "🔔 דיל יומי כאן, בפרטי", on: "✅ מעכשיו תקבלו כאן {n} ביום: {topic}.\nהנה הראשון 👇", set: "עודכן ✅ {n} ביום: {topic}.", menu: "⚙️ {n} ביום: {topic}.\nבחרו נושא או כמות. לעצירה: /stop", off: "⏸ הופסק ונמחק. להפעלה מחדש: /deals", none: "הדילים היומיים לא פעילים כאן. להפעלה: /deals", one: "דיל אחד", two: "2 דילים", b1: "1 ביום", b2: "2 ביום", stop: "⏸ לעצור", edit: "⚙️ נושא / עצירה", now: "עכשיו", was: "במקום", cmdd: "דיל יומי בפרטי: נושא וכמות", cmds: "לעצור את הדילים היומיים" },
  es: { btn: "🔔 Una oferta al día, aquí en privado", on: "✅ Listo. Recibirás aquí {n} al día: {topic}.\nAquí va la primera 👇", set: "Actualizado ✅ {n} al día: {topic}.", menu: "⚙️ {n} al día: {topic}.\nElige tema o cantidad. Para parar: /stop", off: "⏸ Parado y borrado. Para volver a activarlo: /deals", none: "Las ofertas diarias no están activas aquí. Para activarlas: /deals", one: "1 oferta", two: "2 ofertas", b1: "1 al día", b2: "2 al día", stop: "⏸ Parar", edit: "⚙️ Tema / parar", now: "Ahora", was: "antes", cmdd: "Oferta diaria en privado: tema y cantidad", cmds: "Parar las ofertas diarias" },
  en: { btn: "🔔 One deal a day, here in private", on: "✅ Done. You'll get {n} a day here: {topic}.\nHere's the first one 👇", set: "Updated ✅ {n} a day: {topic}.", menu: "⚙️ {n} a day: {topic}.\nPick a topic or how many. To stop: /stop", off: "⏸ Stopped and deleted. To turn it back on: /deals", none: "Daily deals are not on here. To turn them on: /deals", one: "1 deal", two: "2 deals", b1: "1 a day", b2: "2 a day", stop: "⏸ Stop", edit: "⚙️ Topic / stop", now: "Now", was: "was", cmdd: "Daily deal in private: topic and how many", cmds: "Stop the daily deals" },
};
const PTOPIC = {
  he: { all: "🔥 הכול", audio: "🎧 אודיו", coffee: "☕ קפה", tech: "📱 סמארטפון", home: "🏠 לבית", tools: "🔧 כלים", car: "🚗 לרכב", pets: "🐾 חיות מחמד", sports: "🏕 ספורט", fashion: "👗 אופנה", watch: "⌚ שעונים", kids: "🧸 ילדים" },
  es: { all: "🔥 Todo", audio: "🎧 Audio", coffee: "☕ Café", tech: "📱 Móvil", home: "🏠 Hogar", tools: "🔧 Herramientas", car: "🚗 Coche", pets: "🐾 Mascotas", sports: "🏕 Deporte", fashion: "👗 Moda", watch: "⌚ Smartwatch", kids: "🧸 Niños" },
  en: { all: "🔥 Everything", audio: "🎧 Audio", coffee: "☕ Coffee", tech: "📱 Phone", home: "🏠 Home", tools: "🔧 Tools", car: "🚗 Car", pets: "🐾 Pets", sports: "🏕 Outdoors", fashion: "👗 Fashion", watch: "⌚ Smartwatch", kids: "🧸 Kids" },
};
const dayRow = lang => [{ text: PX[lang].btn, callback_data: "day" }];
const pdSlots = g => (PSLOT[g.l] || DSLOT)[g.n];
const pdSay = (g, k) => fill(PX[g.l][k], { n: g.n === 2 ? PX[g.l].two : PX[g.l].one, topic: PTOPIC[g.l][g.t] });
function pdMenu(g, F) {
  const keys = Object.keys(PTOPIC[g.l]).filter(k => (F.d[g.l] || {})[k]), rows = [], mark = (on, x) => (on ? "✓ " : "") + x;
  for (let i = 0; i < keys.length; i += 3) rows.push(keys.slice(i, i + 3).map(k => ({ text: mark(k === g.t, PTOPIC[g.l][k]), callback_data: "pt:" + k })));
  rows.push([{ text: mark(g.n === 1, PX[g.l].b1), callback_data: "pn:1" }, { text: mark(g.n === 2, PX[g.l].b2), callback_data: "pn:2" }, { text: PX[g.l].stop, callback_data: "pstop" }]);
  return { inline_keyboard: rows };
}
function localNow(tz, now) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", hourCycle: "h23" }).formatToParts(now).map(x => [x.type, x.value]));
  return { day: p.year + "-" + p.month + "-" + p.day, hour: Number(p.hour) };
}
const pdPick = (g, F, day) => { const d = ((F.d[g.l] || {})[g.t] || []).find(x => !g.sent[x[0]]); if (d) g.sent[d[0]] = day; return d; };
async function pdSend(env, chat, g, d) {
  const t = PX[g.l], h = x => String(x).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const u = d[6] + (d[6].includes("?") ? "&" : "?") + "subid=" + g.l + "_dm_" + g.t + "&subid1=" + encodeURIComponent(("dm" + (g.s ? "_" + g.s : "")).slice(0, 40));
  const site = "https://dealim.net/" + g.l + "/" + (g.t === "all" ? "" : "niche/" + g.t) + "?ref=dm";
  const text = "<b>" + h(d[1]) + "</b>\n\n" + t.now + ": <b>" + h(d[2]) + "</b> (" + t.was + " <s>" + h(d[3]) + "</s>)\n📉 -" + d[4] + "% " + DX[g.l].vs + "\n\n<i>" + DX[g.l].aff + "</i>";
  const m = { chat_id: chat, parse_mode: "HTML", reply_markup: { inline_keyboard: [[{ text: "🛒 " + DX[g.l].go, url: u }], [{ text: TX[g.l].more, url: site }, { text: t.edit, callback_data: "pmenu" }]] } };
  let r = await tg(env, "sendPhoto", { ...m, photo: d[5], caption: text });
  if (!r.ok && r.error_code === 400) r = await tg(env, "sendMessage", { ...m, text, disable_web_page_preview: true });   // picture refused: same deal as text
  return r;
}
async function pdStart(env, chat, lang, topic, src) {        // sign up (or change topic from a site link) and send the first deal at once
  const F = await dcFeed(), key = "pd:" + chat, cur = await env.CHECK_KV.get(key, "json"), day = localNow(F.tz[lang], new Date()).day;
  const t = topic && (F.d[lang] || {})[topic] ? topic : (cur && !topic && (F.d[lang] || {})[cur.t] ? cur.t : "all");
  if (cur && cur.l === lang && cur.t === t) return tg(env, "sendMessage", { chat_id: chat, text: pdSay(cur, "menu"), reply_markup: pdMenu(cur, F) });
  const g = { n: 1, sent: {}, s: src || "", ...(cur || {}), l: lang, t, day, cnt: 2 }, d = pdPick(g, F, day);   // cnt 2: the next one comes tomorrow
  await env.CHECK_KV.put(key, JSON.stringify(g));
  await tg(env, "sendMessage", { chat_id: chat, text: pdSay(g, d ? "on" : "menu"), reply_markup: pdMenu(g, F) });
  if (d) return pdSend(env, chat, g, d);
}
async function pdStop(env, chat, lang) {
  const key = "pd:" + chat, cur = await env.CHECK_KV.get(key, "json"); if (cur) { await env.CHECK_KV.delete(key); lang = cur.l; }
  return tg(env, "sendMessage", { chat_id: chat, text: PX[lang][cur ? "off" : "none"] });
}
async function onButton(env, c) {
  const done = () => tg(env, "answerCallbackQuery", { callback_query_id: c.id }), m = c.message;
  if (!m || !m.chat || m.chat.type !== "private" || !env.CHECK_KV) return done();
  const chat = m.chat.id, a = String(c.data || ""), cur = await env.CHECK_KV.get("pd:" + chat, "json"), who = await env.CHECK_KV.get("c:" + chat, "json");
  const lang = (cur && cur.l) || (who && who.l) || lng(c.from);
  await done();
  if (a === "day") return pdStart(env, chat, (who && who.l) || lang, "", "bot");
  if (a === "pstop") return pdStop(env, chat, lang);
  if (!cur) return pdStart(env, chat, lang, a.startsWith("pt:") ? a.slice(3) : "", "bot");   // an old menu after /stop
  const F = await dcFeed();
  if (a === "pmenu") return tg(env, "sendMessage", { chat_id: chat, text: pdSay(cur, "menu"), reply_markup: pdMenu(cur, F) });
  const t = a.startsWith("pt:") && (F.d[cur.l] || {})[a.slice(3)] ? a.slice(3) : cur.t, n = a === "pn:1" ? 1 : a === "pn:2" ? 2 : cur.n;
  if (t === cur.t && n === cur.n) return;
  const g = { ...cur, t, n };
  await env.CHECK_KV.put("pd:" + chat, JSON.stringify(g));
  return tg(env, "editMessageText", { chat_id: chat, message_id: m.message_id, text: pdSay(g, "set"), reply_markup: pdMenu(g, F) });
}
async function pdPost(env, now) {                            // called by the 15-minute cron
  if (!env.CHECK_BOT_TOKEN || !env.CHECK_KV) return;
  const F = await dcFeed(), clock = {}; let cursor, posts = 0, on = 0, full = false;
  for (const l in PX) clock[l] = localNow(F.tz[l], now);
  const old = new Date(now - 30 * 864e5).toISOString().slice(0, 10);
  do {
    const L = await env.CHECK_KV.list({ prefix: "pd:", cursor });
    on += L.keys.length;
    for (const k of L.keys) {
      if (posts >= 12) { full = true; break; }               // free plan: 50 subrequests a run, shared with Discord; the rest go out 15 minutes later
      const g = await env.CHECK_KV.get(k.name, "json"); if (!g || !PX[g.l]) continue;
      const { day, hour } = clock[g.l], slot = pdSlots(g).filter(h => hour >= h).length;
      if (hour > 21 || slot === 0) continue;
      if (g.day !== day) { g.day = day; g.cnt = 0; }
      if (g.cnt >= slot) continue;
      for (const x in g.sent) if (g.sent[x] < old) delete g.sent[x];
      g.cnt = slot;
      const d = pdPick(g, F, day);
      await env.CHECK_KV.put(k.name, JSON.stringify(g));     // saved first: a crash may lose a deal but never repeats one
      if (!d) continue;
      const r = await pdSend(env, k.name.slice(3), g, d); posts++;
      if (r.error_code === 403) await env.CHECK_KV.delete(k.name);   // blocked the bot: forget the chat
      else if (!r.ok) console.log("private deal", r.error_code);
      if (r.error_code === 429) return;
    }
    cursor = L.list_complete || full ? null : L.cursor;
  } while (cursor);
  if (!full && await env.CHECK_KV.get("stat:pd") !== String(on)) await env.CHECK_KV.put("stat:pd", String(on));
  if (on) console.log("private daily deals", on, "posts", posts);
}
async function onUpdate(env, u) {
  if (!ME) ME = (await tg(env, "getMe", {})).result || {};
  if (u.callback_query) return onButton(env, u.callback_query);
  if (u.message && u.message.chat && u.message.chat.type === "private") {
    const m = u.message, text = m.text || m.caption || "";
    let lang = lng(m.from), src = "";
    const st = text.match(/^\/start\s+([A-Za-z0-9_]{1,40})/);
    if (st) {                                               // deep link from the site / a post: t.me/<bot>?start=es_coupons, qa1222
      src = st[1].toLowerCase(); const pl = src.slice(0, 3);
      if (pl === "he_" || pl === "es_" || pl === "en_") lang = pl.slice(0, 2);
      if (env.CHECK_KV) await env.CHECK_KV.put("c:" + m.chat.id, JSON.stringify({ l: lang, s: src }), { expirationTtl: 2592000 });
    } else if (env.CHECK_KV) {
      const v = await env.CHECK_KV.get("c:" + m.chat.id, "json"); if (v) { lang = v.l || lang; src = v.s || ""; }
    }
    const dl = st && src.match(/^(he|es|en)_day(?:_([a-z0-9]+))?(?:_([a-z0-9]+))?$/);
    if (dl && env.CHECK_KV) { const top = PTOPIC.en[dl[2]] ? dl[2] : ""; return pdStart(env, m.chat.id, dl[1], top, dl[3] || (top ? "" : dl[2]) || ""); }
    if (/^\/(deals|stop)\b/.test(text) && env.CHECK_KV) return text.startsWith("/stop") ? pdStop(env, m.chat.id, lang) : pdStart(env, m.chat.id, lang, "", "cmd");
    const on = env.CHECK_KV ? !!await env.CHECK_KV.get("pd:" + m.chat.id) : true;   // already gets daily deals: no need to offer them again
    if (/^\/start|^\/help/.test(text) || !text) return tg(env, "sendMessage", { chat_id: m.chat.id, text: fill(TX[lang].start, { bot: ME.username || "" }), reply_markup: chanKb(lang, on), disable_web_page_preview: true });
    const id = await itemId(text);
    if (!id) return tg(env, "sendMessage", { chat_id: m.chat.id, text: TX[lang].bad, reply_markup: chanKb(lang, on), disable_web_page_preview: true });
    const a = await answer(env, id, lang, src);
    if (a.kb) a.kb.inline_keyboard.splice(1, 0, [{ text: TX[lang].share, switch_inline_query: "https://www.aliexpress.com/item/" + id + ".html" }], ...(on ? [] : [dayRow(lang)]), chanRow(lang));   // share the card in any chat (22.12)
    return tg(env, "sendMessage", { chat_id: m.chat.id, text: a.text, reply_markup: a.kb || chanKb(lang, on), disable_web_page_preview: true });
  }
  if (u.inline_query) {
    const q = u.inline_query, lang = lng(q.from), id = await itemId(q.query);
    if (!id) return tg(env, "answerInlineQuery", { inline_query_id: q.id, results: [], cache_time: 5 });
    const a = await answer(env, id, lang, "inl");            // subid1 chk_inl = clicks from shared cards
    if (a.kb && ME.username) a.kb.inline_keyboard.push([{ text: TX[lang].try, url: "https://t.me/" + ME.username + "?start=" + lang + "_inl" }], [{ text: PX[lang].btn, url: "https://t.me/" + ME.username + "?start=" + lang + "_day_inl" }], chanRow(lang));
    const res = a.ok ? [{ type: "article", id: id.slice(-20), title: a.title || "AliExpress", description: TX[lang].buy, input_message_content: { message_text: a.text, disable_web_page_preview: true }, reply_markup: a.kb }] : [];
    return tg(env, "answerInlineQuery", { inline_query_id: q.id, results: res, cache_time: 300, is_personal: false });
  }
}

// ------------------------------------------------------------- Discord ----
// /check <link> (servers, DMs, user install), message menu "Check AliExpress price", /deals (server managers only: 1-2 deals a day in this channel).
// Discord Developer Policy 17: no API Data to ad/affiliate services, so links carry only fixed source codes (dc, dc_feed, dc_audio), never a server, channel or user id, not even hashed.
// State in CHECK_KV: dg:<channel> = settings. A deleted channel or a removed bot deletes its record. Never sends DMs on its own.
const DX = {
  en: { on: "✅ Done. I'll post up to {n} AliExpress deal(s) a day in this channel: {topic}.\nChange it with /deals start, stop it with /deals stop.\n\nThe links are affiliate links: dealim.net may earn a commission, at no extra cost to buyers.", off: "⏸ Stopped. I won't post in this channel.", none: "Daily deals are not on in this channel.", perm: "I can't post in this channel yet. Give me View Channel, Send Messages and Embed Links here, then run /deals start again.", few: "There aren't enough deals on that topic right now. Try another topic.", nolink: "There is no AliExpress product link in that message.", err: "Something went wrong. Please try again in a minute.", now: "Now", was: "was", vs: "vs store price", go: "See the deal", aff: "Affiliate link. Price can change.", all: "all topics" },
  es: { on: "✅ Listo. Publicaré hasta {n} oferta(s) de AliExpress al día en este canal: {topic}.\nPara cambiarlo: /deals start. Para parar: /deals stop.\n\nLos enlaces son de afiliado: dealim.net puede recibir una comisión, sin coste extra para quien compra.", off: "⏸ Parado. No publicaré en este canal.", none: "Las ofertas diarias no están activas en este canal.", perm: "Todavía no puedo publicar en este canal. Dame permiso para ver el canal, enviar mensajes e insertar enlaces, y repite /deals start.", few: "Ahora mismo no hay suficientes ofertas de ese tema. Prueba con otro.", nolink: "Ese mensaje no tiene ningún enlace de producto de AliExpress.", err: "Algo ha fallado. Inténtalo de nuevo en un minuto.", now: "Ahora", was: "antes", vs: "vs precio de la tienda", go: "Ver oferta", aff: "Enlace de afiliado. El precio puede cambiar.", all: "todos los temas" },
  pt: { on: "✅ Pronto. Vou publicar até {n} oferta(s) do AliExpress por dia neste canal: {topic}. Os títulos ficam em inglês e os preços em dólar.\nPara mudar: /deals start. Para parar: /deals stop.\n\nOs links são de afiliado: dealim.net pode ganhar uma comissão, sem custo extra para quem compra.", off: "⏸ Parado. Não vou publicar neste canal.", none: "As ofertas diárias não estão ativas neste canal.", perm: "Ainda não posso publicar neste canal. Preciso de Ver canal, Enviar mensagens e Inserir links. Depois repita /deals start.", few: "Não há ofertas suficientes desse tema agora. Tente outro.", nolink: "Essa mensagem não tem link de produto do AliExpress.", err: "Algo deu errado. Tente de novo em um minuto.", now: "Agora", was: "antes", vs: "vs preço da loja", go: "Ver oferta", aff: "Link de afiliado. O preço pode mudar e não inclui impostos de importação.", all: "todos os temas" },
  he: { on: "✅ הופעל. אפרסם בערוץ הזה עד {n} דילים ביום מאליאקספרס: {topic}.\nלשינוי: /deals start. להפסקה: /deals stop.\n\nהקישורים הם קישורי שותפים: dealim.net עשוי לקבל עמלה, בלי עלות נוספת לקונה.", off: "⏸ הופסק. לא אפרסם בערוץ הזה.", none: "הדילים היומיים לא מופעלים בערוץ הזה.", perm: "אני עוד לא יכול לפרסם בערוץ הזה. תנו לי הרשאות צפייה בערוץ, שליחת הודעות והטמעת קישורים, והפעילו שוב /deals start.", few: "אין כרגע מספיק דילים בנושא הזה. נסו נושא אחר.", nolink: "אין בהודעה הזו קישור למוצר באליאקספרס.", err: "משהו השתבש. נסו שוב בעוד דקה.", now: "עכשיו", was: "במקום", vs: "מול מחיר החנות", go: "לדיל", aff: "קישור שותפים. המחיר עשוי להשתנות.", all: "כל הנושאים" },
};
const DTOPICS = { all: "All topics", audio: "Audio", coffee: "Coffee", tech: "Tech", home: "Home", tools: "Tools", car: "Car", pets: "Pets", sports: "Sports", fashion: "Fashion", watch: "Watches", kids: "Kids" };
const DSLOT = { 1: [12], 2: [11, 18] };                      // local hour from which each daily deal may go out, as in engine/groups.py
const DPERM = 1024 | 2048 | 16384;                           // View Channel, Send Messages, Embed Links
const DCMDS = [
  { name: "check", type: 1, description: "Paste an AliExpress link: price we've seen, matching coupon and a buy link", description_localizations: { "es-ES": "Pega un enlace de AliExpress: precio visto, cupón que encaja y enlace de compra", "es-419": "Pega un enlace de AliExpress: precio visto, cupón que aplica y enlace de compra", "pt-BR": "Cole um link do AliExpress: preço visto, cupom e link de compra", he: "הדביקו קישור מאליאקספרס: מחיר שראינו, קופון מתאים וקישור לקנייה" }, integration_types: [0, 1], contexts: [0, 1, 2], options: [{ type: 3, name: "link", description: "AliExpress product link (app share links work too)", description_localizations: { "es-ES": "Enlace del producto (también los de la app)", "es-419": "Enlace del producto (también los de la app)", "pt-BR": "Link do produto (também os do app)", he: "קישור למוצר (גם מהאפליקציה)" }, required: true, max_length: 600 }] },
  { name: "audio", type: 1, description: "What do I need to connect my audio gear? DAC, amp, cables and total price", description_localizations: { "es-ES": "¿Qué necesito para conectar mi equipo de audio? DAC, ampli, cables y total", "es-419": "¿Qué necesito para conectar mi equipo de audio? DAC, ampli, cables y total", "pt-BR": "O que preciso para ligar meu equipamento de áudio? DAC, amplificador, cabos e total", he: "מה חסר לי כדי לחבר את ציוד האודיו? DAC, מגבר, כבלים ומחיר כולל" }, integration_types: [0, 1], contexts: [0, 1, 2], options: [
    { type: 3, name: "source", description: "Where does the sound come from?", required: true, choices: [["PC or laptop", "pc"], ["Phone, wired", "phone"], ["Phone, Bluetooth", "bt"], ["TV", "tv"], ["Turntable", "tt"], ["RCA or AUX output", "line"]].map(x => ({ name: x[0], value: x[1] })) },
    { type: 3, name: "output", description: "What do you want to connect?", required: true, choices: [["Wired headphones", "hp"], ["Balanced headphones (4.4 mm)", "bal"], ["Passive speakers", "pas"], ["Powered speakers or an amp with RCA", "act"]].map(x => ({ name: x[0], value: x[1] })) },
    { type: 4, name: "budget", description: "Maximum budget, without cables", choices: [50, 100, 200, 300].map(v => ({ name: String(v), value: v })) }] },
  { name: "Check AliExpress price", type: 3, integration_types: [0, 1], contexts: [0, 1, 2] },
  { name: "deals", type: 1, description: "Post 1-2 AliExpress deals a day in this channel (server managers)", description_localizations: { "es-ES": "Publicar 1-2 ofertas de AliExpress al día en este canal (administradores)", "es-419": "Publicar 1-2 ofertas de AliExpress al día en este canal (administradores)", "pt-BR": "Publicar 1-2 ofertas do AliExpress por dia neste canal (administradores)", he: "פרסום 1-2 דילים ביום מאליאקספרס בערוץ הזה (למנהלי השרת)" }, default_member_permissions: "32", integration_types: [0], contexts: [0], options: [
    { type: 1, name: "start", description: "Turn on or change", options: [
      { type: 3, name: "topic", description: "Topic", required: true, choices: Object.keys(DTOPICS).map(k => ({ name: DTOPICS[k], value: k })) },
      { type: 3, name: "language", description: "Language of the deals", required: true, choices: [{ name: "English", value: "en" }, { name: "Español", value: "es" }, { name: "Português", value: "pt" }, { name: "עברית", value: "he" }] },
      { type: 4, name: "per_day", description: "Deals a day (default 1)", choices: [{ name: "1", value: 1 }, { name: "2", value: 2 }] }] },
    { type: 1, name: "stop", description: "Stop posting in this channel" }] },
];
const dcApi = (env, m, path, body) => fetch("https://discord.com/api/v10" + path, { method: m, headers: { Authorization: "Bot " + env.DISCORD_BOT_TOKEN, "content-type": "application/json", "User-Agent": "DiscordBot (https://dealim.net, 1.0)" }, body: body === undefined ? undefined : JSON.stringify(body) });
const dcLang = s => { const c = (s || "").slice(0, 2); return c === "es" ? "es" : c === "pt" ? "pt" : (c === "he" || c === "iw") ? "he" : "en"; };
const hex = s => new Uint8Array((String(s).match(/../g) || []).map(x => parseInt(x, 16)));
let DAPP = null, FEED = null, FEED_T = 0, AUD = null, AUD_T = 0;
async function dcApp(env) { if (!DAPP) { const r = await dcApi(env, "GET", "/applications/@me"); if (!r.ok) throw new Error("discord app " + r.status); DAPP = await r.json(); } return DAPP; }
async function dcFeed() { if (!FEED || Date.now() - FEED_T > 1800e3) { const r = await fetch("https://dealim.net/dc.json", { cf: { cacheTtl: 900 } }); if (!r.ok) throw new Error("dc.json " + r.status); FEED = await r.json(); FEED_T = Date.now(); } return FEED; }
async function dcVerify(env, req, raw) {
  const sig = req.headers.get("X-Signature-Ed25519") || "", ts = req.headers.get("X-Signature-Timestamp") || "";
  if (!/^[0-9a-f]{128}$/i.test(sig) || !ts) return false;
  const key = await crypto.subtle.importKey("raw", hex((await dcApp(env)).verify_key), { name: "Ed25519" }, false, ["verify"]);
  return crypto.subtle.verify({ name: "Ed25519" }, key, hex(sig), new TextEncoder().encode(ts + raw));
}
const dcRows = kb => kb ? [{ type: 1, components: kb.inline_keyboard.flat().filter(b => b.url && b.url.length <= 512).slice(0, 5).map(b => ({ type: 2, style: 5, label: b.text.slice(0, 80), url: b.url })) }] : [];
const dcSay = (content, priv) => Response.json({ type: 4, data: { content, flags: priv ? 64 : 0, allowed_mentions: { parse: [] } } });
async function dcCheck(env, i, lang, text) {                 // runs after the "thinking" answer; the interaction token is enough, no bot permission needed
  let body;
  try {
    const id = await itemId(text);
    if (!id) body = { content: /https?:/.test(text) && !i.data.resolved ? TX[lang].bad : (i.data.resolved ? DX[lang].nolink : TX[lang].bad) };
    else {
      const a = await answer(env, id, lang, "", "dc");
      body = { embeds: [{ description: a.text.replace(/ref=chk/g, "ref=dc").slice(0, 4000), color: a.ok ? 0xe8542f : 0x8a8f98 }], components: dcRows(a.kb) };
    }
  } catch (e) { console.log("discord check", e && e.message); body = { content: DX[lang].err }; }
  const r = await fetch("https://discord.com/api/v10/webhooks/" + i.application_id + "/" + i.token + "/messages/@original", { method: "PATCH", headers: { "content-type": "application/json" }, body: JSON.stringify({ ...body, allowed_mentions: { parse: [] } }) });
  if (!r.ok) console.log("discord edit", r.status);
}
async function dcAudio(i, lang) {                             // same data as /en|es/audio-setup; buy links stay on the site
  if (!AUD || Date.now() - AUD_T > 1800e3) { const r = await fetch("https://dealim.net/dc-audio.json", { cf: { cacheTtl: 900 } }); if (!r.ok) throw new Error("dc-audio " + r.status); AUD = await r.json(); AUD_T = Date.now(); }
  const o = {}; for (const x of i.data.options || []) o[x.name] = x.value;
  const l = lang === "es" ? "es" : "en", A = AUD[l], b = [50, 100, 200, 300].includes(o.budget) ? o.budget : 0, si = A.src.indexOf(o.source), di = A.dst.indexOf(o.output);
  if (si < 0 || di < 0) return dcSay(DX[lang].err, true);
  const m = v => l === "es" ? v.toFixed(2).replace(".", ",") + " €" : "$" + v.toFixed(2), sum = c => c.i.reduce((a, x) => a + A.p[x][1], 0);
  const all = (A.ch[o.source + "-" + o.output] || []).slice().sort((x, y) => sum(x) - sum(y)), f = all.filter(c => !b || sum(c) <= b), rows = f.length < 4 ? f : [f[0], f[Math.floor((f.length - 1) / 2)], f[f.length - 1]];
  const fields = rows.map((c, k) => ({ name: (rows.length === 1 ? A.one : k === 0 ? A.tier[0] : k === rows.length - 1 ? A.tier[b ? 2 : 3] : A.tier[1]) + " · " + m(sum(c)), value: c.i.map((x, n) => A.short[c.c[n]] + " → **" + A.p[x][0] + "** (" + m(A.p[x][1]) + ")").join(" → ") + (A.short[c.c[c.i.length]] ? " → " + A.short[c.c[c.i.length]] : "") }));
  const text = !all.length ? A.nothing : !rows.length ? A.none.replace("{p}", m(sum(all[0]))) : [A.notes[o.source], A.notes[o.output]].filter(Boolean).join("\n") + "\n\n" + A.foot;
  const url = "https://dealim.net/" + l + "/audio-setup?de=" + o.source + "&a=" + o.output + (b ? "&p=" + b : "") + "&ref=dc_audio";
  return Response.json({ type: 4, data: { embeds: [{ title: A.sn[si] + " → " + A.dn[di], description: text.slice(0, 2000), fields, color: 0x1b7f74 }], components: all.length ? dcRows({ inline_keyboard: [[{ text: A.see, url }]] }) : [], allowed_mentions: { parse: [] } } });
}
async function dcDeals(env, i, lang) {
  const sub = (i.data.options || [])[0] || {}, o = {}; for (const x of sub.options || []) o[x.name] = x.value;
  if (!i.guild_id || !(BigInt((i.member && i.member.permissions) || "0") & 40n)) return dcSay(DX[lang].err, true);   // Manage Server or Administrator, also if someone loosened the command's default
  const key = "dg:" + i.channel_id, cur = await env.CHECK_KV.get(key, "json");
  if (sub.name === "stop") { if (cur) await env.CHECK_KV.delete(key); return dcSay(cur ? DX[lang].off : DX[lang].none, true); }
  const l = DX[o.language] ? o.language : "en", topic = DTOPICS[o.topic] ? o.topic : "all", n = o.per_day === 2 ? 2 : 1, F = await dcFeed();
  if (!((F.d[l === "pt" ? "en" : l] || {})[topic] || []).length) return dcSay(DX[lang].few, true);
  if ((Number(BigInt(i.app_permissions || "0") & BigInt(DPERM))) !== DPERM && !(BigInt(i.app_permissions || "0") & 8n)) return dcSay(DX[lang].perm, true);
  await env.CHECK_KV.put(key, JSON.stringify({ sent: {}, day: "", cnt: 0, ...(cur || {}), l, t: topic, n }));
  return dcSay(fill(DX[l].on, { n, topic: topic === "all" ? DX[l].all : DTOPICS[topic] }), false);
}
async function dcInteraction(env, ctx, req) {
  const raw = await req.text();
  if (!await dcVerify(env, req, raw).catch(e => { console.log("discord verify", e && e.message); return false; })) return new Response("bad signature", { status: 401 });
  const i = JSON.parse(raw), lang = dcLang(i.locale);
  if (i.type === 1) return Response.json({ type: 1 });
  if (i.type !== 2) return dcSay(DX[lang].err, true);
  if (i.data.name === "deals") return dcDeals(env, i, lang).catch(e => { console.log("discord deals", e && e.message); return dcSay(DX[lang].err, true); });
  if (i.data.name === "audio") return dcAudio(i, lang).catch(e => { console.log("discord audio", e && e.message); return dcSay(DX[lang].err, true); });
  const m = i.data.type === 3 ? ((i.data.resolved || {}).messages || {})[i.data.target_id] || {} : null;
  const text = m ? [m.content, ...(m.embeds || []).map(e => e.url)].filter(Boolean).join(" ") : String(((i.data.options || [])[0] || {}).value || "");
  const links = text.match(/https?:\/\/[^\s<>"]+/g) || [], link = links.find(u => { try { return ALI.test(new URL(u).hostname); } catch (e) { return false; } }) || "";
  ctx.waitUntil(dcCheck(env, i, lang, link));
  return Response.json({ type: 5, data: { flags: m ? 64 : 0 } });
}
async function dcPost(env, now) {                            // called by the 15-minute cron
  if (!env.DISCORD_BOT_TOKEN || !env.CHECK_KV) return;
  const F = await dcFeed(); let cursor, posts = 0, on = 0;
  do {
    const L = await env.CHECK_KV.list({ prefix: "dg:", cursor });
    for (const k of L.keys) {
      if (posts >= 15) break;                                // free plan: 50 subrequests a run; the rest go out 15 minutes later
      const g = await env.CHECK_KV.get(k.name, "json"); if (!g) continue; on++;
      const dl = g.l === "pt" ? "en" : g.l, tz = g.l === "pt" ? "America/Sao_Paulo" : F.tz[dl];
      const p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", hourCycle: "h23" }).formatToParts(now).map(x => [x.type, x.value]));
      const day = p.year + "-" + p.month + "-" + p.day, hour = Number(p.hour), slot = DSLOT[g.n].filter(h => hour >= h).length;
      if (g.day !== day) { g.day = day; g.cnt = 0; }
      if (hour > 21 || g.cnt >= slot) continue;
      const old = new Date(now - 30 * 864e5).toISOString().slice(0, 10);
      for (const x in g.sent) if (g.sent[x] < old) delete g.sent[x];
      g.cnt = slot;                                          // a missed morning deal is not made up in the evening
      const d = ((F.d[dl] || {})[g.t] || []).find(x => !g.sent[x[0]]);
      if (d) g.sent[d[0]] = day;
      await env.CHECK_KV.put(k.name, JSON.stringify(g));     // saved first: a crash may lose a deal but never repeats one
      if (!d) continue;
      const t = DX[g.l], u = d[6] + (d[6].includes("?") ? "&" : "?") + "subid=" + g.l + "_dc_" + g.t + "&subid1=dc_feed", site = "https://dealim.net/" + dl + "/" + (g.t === "all" ? "" : "niche/" + g.t) + "?ref=dc_feed";
      const r = await dcApi(env, "POST", "/channels/" + k.name.slice(3) + "/messages", { embeds: [{ title: d[1], description: t.now + ": **" + d[2] + "** (" + t.was + " ~~" + d[3] + "~~)\n📉 -" + d[4] + "% " + t.vs + "\n\n" + t.aff, image: { url: d[5] }, color: 0xe8542f }], components: dcRows({ inline_keyboard: [[{ text: "🛒 " + t.go, url: u }, { text: TX[g.l].more, url: site }]] }), allowed_mentions: { parse: [] } });
      posts++;
      if (r.status === 403 || r.status === 404) await env.CHECK_KV.delete(k.name);   // removed or not allowed any more: forget the channel
      else if (!r.ok) console.log("discord post", r.status);
      if (r.status === 429) return;
    }
    cursor = L.list_complete || posts >= 15 ? null : L.cursor;
  } while (cursor);
  if (on) console.log("discord channels", on, "posts", posts);
}
async function dcSetup(env, origin) {                        // idempotent: opening it again changes nothing
  DAPP = null; const app = await dcApp(env), url = origin + "/dc", inst = { scopes: ["applications.commands"] };
  const sum = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(DCMDS) + url + "v1")).then(h => [...new Uint8Array(h)].slice(0, 8).map(b => b.toString(16).padStart(2, "0")).join(""));
  const invite = "https://discord.com/oauth2/authorize?client_id=" + app.id;
  const look = await env.CHECK_KV.get("dc:look") === "1" ? "set" : await dcLook(env);
  if (app.interactions_endpoint_url === url && await env.CHECK_KV.get("dc:setup") === sum) return { ok: true, description: "already set", invite, look, servers: app.approximate_guild_count, users: app.approximate_user_install_count };
  const a = await dcApi(env, "PATCH", "/applications/@me", { interactions_endpoint_url: url, description: "Paste an AliExpress link and get the price we've seen, a coupon that fits and a buy link. /audio shows what you need to connect your audio gear. Server managers can also turn on 1-2 deals a day on one topic. Free. Reads no messages. Links are affiliate links.\nhttps://dealim.net/en/discord", tags: ["AliExpress", "Deals", "Coupons", "Shopping", "Price"], integration_types_config: { 0: { oauth2_install_params: { scopes: ["applications.commands", "bot"], permissions: String(DPERM) } }, 1: { oauth2_install_params: { ...inst, permissions: "0" } } } });
  if (!a.ok) return { ok: false, step: "app", status: a.status, error: (await a.text()).slice(0, 400) };
  const c = await dcApi(env, "PUT", "/applications/" + app.id + "/commands", DCMDS);
  if (!c.ok) return { ok: false, step: "commands", status: c.status, error: (await c.text()).slice(0, 400) };
  await env.CHECK_KV.put("dc:setup", sum);
  return { ok: true, description: "set", invite, look };
}
async function dcLook(env) {                                 // icon + profile banner, once. To change them: replace the files and raise "1" in both places
  const img = async f => { const r = await fetch("https://raw.githubusercontent.com/ashbaruh/deals-system/main/webgen/og/" + f); if (!r.ok) throw new Error(f + " " + r.status); const b = new Uint8Array(await r.arrayBuffer()); let s = ""; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return "data:image/png;base64," + btoa(s); };
  try {
    const icon = await img("discord-icon.png"), a = await dcApi(env, "PATCH", "/applications/@me", { icon }), u = await dcApi(env, "PATCH", "/users/@me", { avatar: icon, banner: await img("discord-banner.png") });
    if (a.ok && u.ok) { await env.CHECK_KV.put("dc:look", "1"); return "just set"; }
    return "app " + a.status + ", user " + u.status + " " + (u.ok ? "" : (await u.text()).slice(0, 200));
  } catch (e) { return "error " + (e && e.message); }
}

export default {
  async scheduled(event, env, ctx) { if (event.cron === "*/15 * * * *") { ctx.waitUntil(dispatch(env, "bot.yml", {})); ctx.waitUntil(dcPost(env, new Date()).catch(e => console.log("discord cron", e && e.message)).then(() => pdPost(env, new Date())).catch(e => console.log("private cron", e && e.message))); } else if (event.cron === "37 17 * * *") ctx.waitUntil(dispatch(env, "live.yml", { target: "youtube", lang: "en", stream: "true" })); else ctx.waitUntil(dispatch(env, "run.yml", {})); },
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (url.pathname === "/tg/check/setup" && env.CHECK_BOT_TOKEN) {
      const info = await tg(env, "getWebhookInfo", {});
      const want = ["message", "inline_query", "callback_query"], has = (info.result || {}).allowed_updates || [], stat = env.CHECK_KV ? Number(await env.CHECK_KV.get("stat:pd") || 0) : 0;
      if (info.result && info.result.url === url.origin + "/tg/check" && want.every(x => has.includes(x))) return Response.json({ ok: true, description: "already set", private: stat });
      const r = await tg(env, "setWebhook", { url: url.origin + "/tg/check", secret_token: await hookSecret(env), allowed_updates: want });   // idempotent: anyone calling it cannot reset or drop updates (22.12 QA)
      for (const l in PX) await tg(env, "setMyCommands", { commands: [{ command: "deals", description: PX[l].cmdd }, { command: "stop", description: PX[l].cmds }], scope: { type: "all_private_chats" }, ...(l === "en" ? {} : { language_code: l }) });
      return new Response(JSON.stringify({ ok: r.ok, description: r.description }), { headers: { "content-type": "application/json" } });
    }
    if (url.pathname === "/tg/check" && req.method === "POST" && env.CHECK_BOT_TOKEN) {
      if (req.headers.get("X-Telegram-Bot-Api-Secret-Token") !== await hookSecret(env)) return new Response("no", { status: 403 });
      const u = await req.json();
      ctx.waitUntil(onUpdate(env, u).catch(e => console.log("check bot", e && e.message)));
      return new Response("ok");
    }
    if (url.pathname === "/dc" && req.method === "POST" && env.DISCORD_BOT_TOKEN) return dcInteraction(env, ctx, req);
    if (url.pathname === "/dc/setup" && env.DISCORD_BOT_TOKEN) return Response.json(await dcSetup(env, url.origin).catch(e => ({ ok: false, error: e && e.message })));
    return new Response("dealim scheduler alive");
  },
};
