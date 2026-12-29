/* Numbers that a video says but the phone in it does not show, asked from the same engine and catalogue. `node audio_shorts/facts.js '[["drive","amp","speaker",3,"mid"]]'` */
const E = require("../gear/engine.js"), C = require("../gear/catalog.json"), g = i => { const x = C.items.find(p => p.id === i); if (!x) throw Error("no record " + i); return x; };
const F = {
  drive: (a, s, m, l) => { const d = E.drive(g(a), g(s), m, l).findings.find(x => /^level_/.test(x.code)).data; return [d.lo, d.hi, d.need]; },
  // [speakers this amplifier plays loud enough with room to spare, near the limit, too quiet] among all current speakers with published figures
  catalogue: (a, m, l) => { const n = { level_ok: 0, level_edge: 0, level_short: 0 }; C.items.filter(p => p.type === "speaker" && !["center", "height"].includes(p.role) && p.status !== "quarantine").forEach(s => { const f = E.drive(g(a), s, m, l).findings.find(x => /^level_/.test(x.code)); if (f) n[f.code]++; }); return Object.values(n); },
};
console.log(JSON.stringify(JSON.parse(process.argv[2]).map(([n, ...a]) => F[n](...a))));
