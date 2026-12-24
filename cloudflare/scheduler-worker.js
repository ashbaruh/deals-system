// dealim scheduler + "paste a link" bot. Secrets: GH_TOKEN; CHECK_BOT_TOKEN (the check bot); ADMITAD_CLIENT_ID + ADMITAD_B64 (API, scope aliexpress_commission). KV binding CHECK_KV: chat -> {lang, source} for 30 days.
// Crons: "5 7,12,17,22 * * *" UTC = 4 deals runs a day (since 28.11); "*/15 * * * *" = community bot (since 21.12). Live only on request.
// Bot: Telegram webhook POST /tg/check (secret header). GET /tg/check/setup points the webhook here. Buy links only with a known commission (CLAUDE.md).
const dispatch = (env, wf, inputs) => fetch("https://api.github.com/repos/ashbaruh/deals-system/actions/workflows/" + wf + "/dispatches", { method: "POST", headers: { Authorization: "Bearer " + env.GH_TOKEN, Accept: "application/vnd.github+json", "User-Agent": "dealim-scheduler" }, body: JSON.stringify({ ref: "main", inputs: inputs }) }).then(r => console.log(wf, r.status));

const TX = {
  es: { start: "👋 Pega aquí un enlace de AliExpress (también los de la app) y te digo el precio que hemos visto, el cupón que encaja y te doy un enlace para comprarlo.\n\nTambién en cualquier chat: escribe @{bot} y pega el enlace.", seen: "Precio visto el {d}: {p}", was: " (antes {o}, -{x}%)", cup: "🎟️ Cupón: {c} ({off} de descuento desde {min}). Copia el código al pagar.", cupn: "🎟️ Este producto no llega a ningún cupón por sí solo. Calcula tu cesta: dealim.net/es/coupons?ref=chk", ok: "✅ Este producto está en el programa de afiliados, pero aún no tenemos su historial de precio.", buy: "🛒 Ver en AliExpress", aff: "Enlace de afiliado: dealim.net puede ganar una comisión, sin coste extra para ti. El precio puede cambiar.", no: "No puedo verificar este producto, así que no te doy enlace. Ofertas revisadas: dealim.net/es/?ref=chk", bad: "Envíame un enlace de producto de AliExpress (aliexpress.com/item/... o a.aliexpress.com/...).", more: "Más ofertas", share: "📤 Compartir en un chat", try: "🔎 Comprobar otro producto" },
  en: { start: "👋 Paste an AliExpress link here (app share links too) and I'll tell you the price we've seen, the coupon that fits and give you a link to buy it.\n\nWorks in any chat too: type @{bot} and paste the link.", seen: "Price seen on {d}: {p}", was: " (was {o}, -{x}%)", cup: "🎟️ Coupon: {c} ({off} off from {min}). Enter it at checkout.", cupn: "🎟️ This item alone doesn't reach a coupon. Check your cart: dealim.net/en/?ref=chk", ok: "✅ This item is in the affiliate program, but we don't have its price history yet.", buy: "🛒 View on AliExpress", aff: "Affiliate link: dealim.net may earn a commission, at no extra cost to you. Prices can change.", no: "I can't verify this product, so I won't give you a link. Checked deals: dealim.net/en/?ref=chk", bad: "Send me an AliExpress product link (aliexpress.com/item/... or a.aliexpress.com/...).", more: "More deals", share: "📤 Share in a chat", try: "🔎 Check another product" },
  he: { start: "👋 הדביקו כאן קישור מאליאקספרס (גם מהאפליקציה) ואגיד לכם באיזה מחיר ראינו אותו, איזה קופון מתאים, ואתן קישור לקנייה.\n\nעובד גם בכל צ'אט: כותבים @{bot} ומדביקים את הקישור.", seen: "מחיר שראינו ב-{d}: {p}", was: " (במקום {o}, -{x}%)", cup: "🎟️ קופון: {c} ({off} הנחה מעל {min}). מזינים בקופה.", cupn: "🎟️ המוצר לבד לא מגיע לאף קופון. מחשבון לסל: dealim.net/he/coupons?ref=chk", ok: "✅ המוצר בתוכנית השותפים, אבל עוד אין לנו היסטוריית מחיר שלו.", buy: "🛒 לאליאקספרס", aff: "קישור שותפים: dealim.net עשוי לקבל עמלה, בלי עלות נוספת לכם. המחיר יכול להשתנות.", no: "אני לא יכול לוודא את המוצר הזה, ולכן לא אתן קישור. דילים שנבדקו: dealim.net/he/?ref=chk", bad: "שלחו לי קישור למוצר באליאקספרס (aliexpress.com/item/... או a.aliexpress.com/...).", more: "עוד דילים", share: "📤 לשתף בצ'אט", try: "🔎 לבדוק מוצר אחר" },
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
async function answer(env, id, lang, src) {
  const D = await data(), t = TX[lang], p = id && D.p[id];
  const [sym, rate] = D.cur[lang];
  const money = usd => lang === "he" ? (usd * rate).toFixed(2) + " " + sym : sym + (usd * rate).toFixed(2);
  const link = D.base + "?ulp=" + encodeURIComponent("https://www.aliexpress.com/item/" + id + ".html") + "&subid=" + lang + "_bot_check&subid1=" + encodeURIComponent(src ? ("chk_" + src).slice(0, 40) : "chk");
  const kb = { inline_keyboard: [[{ text: t.buy, url: link }], [{ text: t.more, url: "https://dealim.net/" + lang + "/?ref=chk" }]] };
  if (p) {
    let s = (p.t[lang] || p.t.en || p.t.es || p.t.he || "") + "\n\n" + fill(t.seen, { d: p.s.split("-").reverse().join("."), p: money(p.u) });
    if (p.o) s += fill(t.was, { o: money(p.o), x: Math.round((1 - p.u / p.o) * 100) });
    const val = p.u * (D.codes[lang][0] && D.codes[lang][0][3] === "€" ? D.cur.es[1] : 1);
    const ok = D.codes[lang].filter(c => val >= c[2]).sort((a, b) => b[1] - a[1])[0];
    const cs = (c, i) => (c[3] === "€" ? c[i] + " €" : "$" + c[i]);
    s += (ok ? "\n" + fill(t.cup, { c: ok[0], off: cs(ok, 1), min: cs(ok, 2) }) : (D.codes[lang].length ? "\n" + t.cupn : "")) + "\n\n" + t.aff;   // no coupon line when the language has no codes
    return { text: s, kb, title: p.t[lang] || p.t.en || "", ok: true };
  }
  const r = await apiRate(env, id);
  if (r && r.v > 0) { const nm = (r.name || "").slice(0, 90); return { text: (nm ? nm + "\n\n" : "") + t.ok + "\n\n" + t.aff, kb, title: nm || ("AliExpress " + id), ok: true }; }
  return { text: t.no, kb: null, title: "", ok: false };
}
async function onUpdate(env, u) {
  if (!ME) ME = (await tg(env, "getMe", {})).result || {};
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
    if (/^\/start|^\/help/.test(text) || !text) return tg(env, "sendMessage", { chat_id: m.chat.id, text: fill(TX[lang].start, { bot: ME.username || "" }), disable_web_page_preview: true });
    const id = await itemId(text);
    if (!id) return tg(env, "sendMessage", { chat_id: m.chat.id, text: TX[lang].bad, disable_web_page_preview: true });
    const a = await answer(env, id, lang, src);
    if (a.kb) a.kb.inline_keyboard.splice(1, 0, [{ text: TX[lang].share, switch_inline_query: "https://www.aliexpress.com/item/" + id + ".html" }]);   // share the card in any chat (22.12)
    return tg(env, "sendMessage", { chat_id: m.chat.id, text: a.text, reply_markup: a.kb || undefined, disable_web_page_preview: true });
  }
  if (u.inline_query) {
    const q = u.inline_query, lang = lng(q.from), id = await itemId(q.query);
    if (!id) return tg(env, "answerInlineQuery", { inline_query_id: q.id, results: [], cache_time: 5 });
    const a = await answer(env, id, lang, "inl");            // subid1 chk_inl = clicks from shared cards
    if (a.kb && ME.username) a.kb.inline_keyboard.push([{ text: TX[lang].try, url: "https://t.me/" + ME.username + "?start=" + lang + "_inl" }]);
    const res = a.ok ? [{ type: "article", id: id.slice(-20), title: a.title || "AliExpress", description: TX[lang].buy, input_message_content: { message_text: a.text, disable_web_page_preview: true }, reply_markup: a.kb }] : [];
    return tg(env, "answerInlineQuery", { inline_query_id: q.id, results: res, cache_time: 300, is_personal: false });
  }
}

export default {
  async scheduled(event, env, ctx) { if (event.cron === "*/15 * * * *") ctx.waitUntil(dispatch(env, "bot.yml", {})); else if (event.cron === "37 17 * * *") ctx.waitUntil(dispatch(env, "live.yml", { target: "youtube", lang: "en", stream: "true" })); else ctx.waitUntil(dispatch(env, "run.yml", {})); },
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (url.pathname === "/tg/check/setup" && env.CHECK_BOT_TOKEN) {
      const info = await tg(env, "getWebhookInfo", {});
      if (info.result && info.result.url === url.origin + "/tg/check") return new Response(JSON.stringify({ ok: true, description: "already set" }), { headers: { "content-type": "application/json" } });
      const r = await tg(env, "setWebhook", { url: url.origin + "/tg/check", secret_token: await hookSecret(env), allowed_updates: ["message", "inline_query"] });   // idempotent: anyone calling it cannot reset or drop updates (22.12 QA)
      return new Response(JSON.stringify({ ok: r.ok, description: r.description }), { headers: { "content-type": "application/json" } });
    }
    if (url.pathname === "/tg/check" && req.method === "POST" && env.CHECK_BOT_TOKEN) {
      if (req.headers.get("X-Telegram-Bot-Api-Secret-Token") !== await hookSecret(env)) return new Response("no", { status: 403 });
      const u = await req.json();
      ctx.waitUntil(onUpdate(env, u).catch(e => console.log("check bot", e && e.message)));
      return new Response("ok");
    }
    return new Response("dealim scheduler alive");
  },
};
