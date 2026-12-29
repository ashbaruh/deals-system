"""A new item without a person: takes the next amplifier + speaker pair from the catalogue, asks the engine, writes script and card.
Rules: both models have a source, a rated sensitivity, the impedance is verified as safe, the verdict is not based on a conflict, brands not used in the last items, no repeat (ledger of topics in gear_media/index.json)."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = r"""
const E=require('./gear/engine.js'),C=require('./gear/catalog.json'),done=new Set(JSON.parse(process.argv[1])),out=[];
const A=C.items.filter(p=>p.type==='amp'&&!p.kind&&p.status!=='quarantine'&&E.has(p,'inputs','line')!==false&&!p.old),S=C.items.filter(p=>p.type==='speaker'&&(p.role||'')!=='center'&&p.status!=='quarantine'&&!p.old);
const usd=p=>p.f.price?p.f.price.v:0;
for(const a of A)for(const s of S){const k=a.id+'__'+s.id;if(done.has(k)||!usd(a)||!usd(s))continue;const r=E.drive(a,s,3,'mid'),l=r.findings.find(x=>/^level_/.test(x.code)),z=r.findings.find(x=>/^z_/.test(x.code));
 if(!((s.f.znom&&s.f.znom.v>=6)||a.f.w4))continue;if(!l||r.findings.some(x=>/^z_.*unk$/.test(x.code))||l.data.est||l.data.assumed||r.findings.some(x=>x.code==='sens_conflict'))continue;const ratio=usd(s)/usd(a);if(ratio<.3||ratio>2.5)continue;
 out.push({k,a:a.brand+' '+a.model,s:s.brand+' '+s.model,ab:a.brand,sb:s.brand,aid:a.id,sid:s.id,d:l.data,code:l.code,z:z?z.code:null,zd:z?z.data:null,w:E.val(a,'w8')||null,src:[a.src[0].u,s.src[0].u],score:Math.abs(Math.log(ratio))+(l.code==='level_ok'?.3:0)})}
out.sort((x,y)=>x.score-y.score||(x.k<y.k?-1:1));console.log(JSON.stringify(out.slice(0,40)))"""


def next_pair(done: list, recent: list) -> dict:
    r = json.loads(subprocess.run(["node", "-e", JS, json.dumps(done)], capture_output=True, text=True, cwd=ROOT, check=True).stdout)
    fresh = [x for x in r if x["ab"] not in recent and x["sb"] not in recent]
    if not (fresh or r):
        raise SystemExit("no verified pair left")
    return (fresh or r)[0]


def script(p: dict, lang: str) -> dict:
    rng = lambda a, b: f"{a:g}" if a == b else f"{a:g}–{b:g}"
    d, es = p["d"], lang == "es"
    n = lambda v: (f"{v:g}".replace(".", " coma " if es else " point "))
    good = p["code"] == "level_ok"
    low = p["z"] in ("z_low_unk", "z_unk")
    if es:
        verdict = "Sí, con margen." if good else "Sí, para un volumen normal." if p["code"] == "level_edge" else "Justo: puede faltar en los picos."
        warn = ("Falta un dato: mira la impedancia que admite el amplificador." if low else "Lo que no dice el cálculo: cómo suenan juntos.")
        return {"title": f"¿Puede el {p['a']} con los {p['s']}?", "scenes": [
            {"kind": "title", "big": f"{p['a']}\n+ {p['s']}", "say": ["¿Puede este amplificador con estos altavoces?"]},
            {"kind": "bars", "big": verdict, "rows": [["Llega a", d["lo"], d["hi"]], ["Necesitas", d["need"], d["need"]]], "small": [f"{d['w']} W por altavoz, a {str(d['dist']).replace('.', ',')} m"], "say": [verdict, f"A {n(d['dist'])} metros calculamos picos de {n(d['lo'])} a {n(d['hi'])} decibelios. Para un salón animado hacen falta unos {n(d['need'])}."]},
            {"kind": "text", "big": "Por qué no bastan los vatios", "small": [f"Sensibilidad: {rng(d['slo'], d['shi']).replace('.', ',')} dB", "3 dB más = la mitad de vatios"], "say": ["Los vatios solos no bastan. Cuentan también la sensibilidad y la distancia."]},
            {"kind": "text", "big": "Antes de comprar", "small": [warn], "say": [warn]},
            {"kind": "end", "big": "Comprueba tu pareja", "say": ["Comprueba tu propia pareja, gratis."]}]}
    verdict = "Yes, with room to spare." if good else "Yes, at normal volume." if p["code"] == "level_edge" else "Tight: peaks may fall short."
    warn = ("One fact is missing: check the impedance the amplifier allows." if low else "What the numbers can't tell you: how they sound together.")
    return {"title": f"Can the {p['a']} drive the {p['s']}?", "scenes": [
        {"kind": "title", "big": f"{p['a']}\n+ {p['s']}", "say": ["Can this amplifier drive these speakers?"]},
        {"kind": "bars", "big": verdict, "rows": [["Reaches", d["lo"], d["hi"]], ["You need", d["need"], d["need"]]], "small": [f"{d['w']} W per speaker, at {d['dist']} m"], "say": [verdict, f"At {n(d['dist'])} metres we calculate peaks of {n(d['lo'])} to {n(d['hi'])} decibels. A lively living room needs about {n(d['need'])}."]},
        {"kind": "text", "big": "Why watts alone don't tell you", "small": [f"Sensitivity: {rng(d['slo'], d['shi'])} dB", "3 dB more = half the watts"], "say": ["Watts alone don't tell you. Sensitivity and distance count just as much."]},
        {"kind": "text", "big": "Before you buy", "small": [warn], "say": [warn]},
        {"kind": "end", "big": "Check your own pair", "say": ["Check your own pair, for free."]}]}
