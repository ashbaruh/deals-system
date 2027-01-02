"""Pages of the audio advisor (28.12.2026): the tool on top of /{en,es}/audio-setup, one entry page per route, help pages,
catalogue with sources, embed + demo, audio feed, counting pages. Neutral gear, no buy links (exception in CLAUDE.md)."""
import hashlib
import html
import json
import re
import shutil
from pathlib import Path

from gear.draw import pictures as _pictures
from gear.topics import TOPICS

from webgen import audio_shell as AU  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://dealim.net"
LANGS2 = ("en", "es")
ACTS = ("cheaper", "sound", "bass", "tight", "dialog", "cinema", "warm", "detail", "smaller", "cables", "quiet", "amp", "speakers", "sub", "brand", "plus10", "minus20")   # same list as engine.js
e = html.escape
ROUTES = {
    "build": {"en": ("build-a-system", "Build a sound system for your room and budget", "Up to three systems that fit your room, use and budget. Then change them with one press: cheaper, more bass, smaller speakers, or built around what you own.", "“Films and music, $1,200, sofa on the wall” returns a receiver package, a stereo package and a cheaper way, each with its cables and its main drawback."),
              "es": ("montar-un-sistema", "Monta un sistema de sonido para tu salón y tu presupuesto", "Hasta tres sistemas para tu salón, uso y presupuesto. Después cámbialos con un toque: más barato, más graves, altavoces más pequeños o a partir de lo que ya tienes.", "«Cine y música, 1.000 €, sofá contra la pared» devuelve un conjunto con receptor, uno estéreo y una vía más barata, cada uno con sus cables y su pega principal.")},
    "amp": {"en": ("amplifier-for-my-speakers", "Find a matching amplifier for your speakers", "Choose your speakers, a budget for the amplifier only, and your distance. You get up to three that suit them, with reasons, limits, sources and confidence.", "Speakers printed as 8 ohm that fall to 2.9 ohm: an amplifier with figures only for 8 ohm is not suggested, however cheap it is, because nothing is documented for those dips."),
            "es": ("amplificador-para-mis-altavoces", "Busca el amplificador adecuado para tus altavoces", "Elige tus altavoces, un presupuesto solo para el amplificador y tu distancia. Verás hasta tres que encajan, con motivos, límites, fuentes y seguridad.", "Altavoces de «8 ohmios» que bajan a 2,9: no proponemos un amplificador con datos solo a 8 ohmios, por barato que sea, porque de esas bajadas no hay nada documentado.")},
    "upgrade": {"en": ("upgrade", "What should I upgrade first in my audio system?", "Enter what you own, new or old. See what to keep, what to try for free, what limits you and the next purchase, if one is justified.", "Old speakers and a receiver with weak bass: you get three free position tests before any subwoofer is mentioned."),
                "es": ("mejorar-mi-equipo", "¿Qué mejoro primero en mi equipo de sonido?", "Escribe lo que tienes, nuevo o antiguo. Verás qué conservar, qué probar gratis, qué te limita y la próxima compra, si se justifica.", "Altavoces antiguos y un receptor con graves flojos: verás tres pruebas gratis de posición antes de que aparezca ningún subwoofer.")},
    "check": {"en": ("check-compatibility", "Will this amp, speaker, sub and TV work together?", "Check a whole chain: sockets, cables, impedance, loudness at your seat and subwoofer outputs. Proven mismatches and unknown facts are kept apart.", "TV → receiver → speakers → sub: each link gets its cable, a verdict and the source it is based on."),
              "es": ("comprobar-compatibilidad", "¿Son compatibles este amplificador, altavoces, sub y tele?", "Comprueba toda la cadena: tomas, cables, impedancia, volumen en tu asiento y salidas de subwoofer. Lo incompatible y lo no verificado van aparte.", "Tele → receptor → altavoces → sub: cada unión lleva su cable, un veredicto y la fuente en que se basa.")},
    "fix": {"en": ("fix-sound-problem", "Fix a sound problem, one change at a time", "Unclear speech, boomy bass, wrong side, late sound or tiring treble: one reversible change, compare, keep it or undo it.", "“I can't make out speech” starts with the speech mode, asks if it got better, and tells you how to undo it before the next step."),
            "es": ("resolver-problema-de-sonido", "Resuelve un problema de sonido, un cambio cada vez", "Voces poco claras, graves que retumban, lados cruzados, sonido tarde o agudos que cansan: un cambio reversible, compara y decide.", "«No entiendo los diálogos» empieza por el modo de voz, pregunta si ha mejorado y explica cómo deshacerlo antes del siguiente paso.")},
    "compare": {"en": ("compare", "Compare two or three audio models", "What the difference in sensitivity, bass, power and channels means at home, which facts are missing, and what the facts say about the price gap.", "Two bookshelf speakers 3 dB apart: one needs half the power. If the bass figures were measured differently, you are told so."),
                "es": ("comparar", "Compara dos o tres modelos de audio", "Qué significa en casa la diferencia de sensibilidad, graves, potencia y canales, qué datos faltan y qué dicen los datos de la diferencia de precio.", "Dos altavoces de estantería con 3 dB de diferencia: uno necesita la mitad de potencia. Si los graves se midieron distinto, te lo decimos.")},
}
T = {
    "en": {"h1": "Audio advisor: build, upgrade, check, fix, compare", "title": "Audio setup advisor: build, upgrade, check and fix your sound", "meta": "Free audio advisor: systems for your room and budget, compatibility and cables, step-by-step sound fixes and model comparison, with a source for every fact. No sign-up.",
           "lead": "What do you want to do? No sign-up, no ads in the results, and a source next to every fact.", "ex": "Example", "start": "Start", "old": "Quick cable finder: source, destination, budget", "oldp": "The original finder with AliExpress DACs and amplifiers. Its links are affiliate links; the advisor above has none.", "help": "Common questions", "all": "All the tools",
           "cat": "Catalogue and sources", "layouts": "2.0 to 7.1.4 explained", "ans": "Short answer", "upd": "Checked", "by": "Recommendations follow published specifications and written rules. No commission changes the order, and there are no buy links in the advisor.", "load": "Loading the tool…", "video": "Watch", "src": "Sources", "ai": "Video narrated by a synthetic voice.",
           "c_t": "Audio catalogue: verified models and sources", "c_m": "Every model the audio advisor knows, with its sources, date checked, prices by country and coverage by brand.", "c_h": "Audio catalogue and sources", "c_p": "{n} models from {b} brands, {f} facts, each with a source and a date. {r} models have enough verified facts for our matching rules; the rest are identified, and the tool says which fact is missing. {p} have a shop price with country, currency, unit and date. This says nothing about the share of the market we cover.",
           "c_br": "Brands and how far we got", "c_brp": "Full: every model on file has the facts the rules need. Partial: some do. Missing: no record yet. The state is worked out from the records on every build.", "c_brc": ["Brand", "State", "Models", "Ready to match", "With a price"], "c_st": {"full": "full", "partial": "partial", "missing": "missing"},
           "c_miss": "No record yet: {m}. You can type any missing model into the tool yourself.", "c_why": {"terms": "the maker's terms do not allow automated reading or reuse", "down": "the maker's site could not be read", "": "no suitable source yet"},
           "c_rev": "Reviews: for some models we link to independent measurements and professional reviews. We copy no text, score or number from them, because their terms do not allow it. Owner reviews: not enough information; we found no source whose terms allow a summary.", "c_q": "How it stays current: every two months a cloud run checks the sources, and a separate review completes facts, prices and new models. A record that fails its checks is set aside and the last good version stays online.", "c_cols": ["Model", "Type", "Facts", "Price on file", "Sources"], "c_old": "earlier model", "none": "none",
           "e_t": "Add the amplifier and speaker checker to your site", "e_m": "Free embeddable audio compatibility checker: copy one iframe. No link requirement, no tracking of your readers.", "e_h": "Embed the compatibility checker", "e_p": "Copy the code and paste it into a page or post that accepts HTML. It is free, needs no account, and we do not ask for a link. The frame contains one visible line that opens the full tool.", "e_c": "Copy code", "e_d": "Live demo", "open": "Open the full audio advisor",
           "l_t": "2.0, 2.1, 5.1, 7.1.4: what each speaker layout adds", "l_m": "Ear-level speakers, bass channel and height channels explained with drawings, plus what your receiver decodes against what it can power.", "l_h": "2.0 to 7.1.4: what each layout adds", "l_s": "The first number is speakers at ear height, the second is the bass channel, the third is speakers above you. Go up only when you have a place for the extra speakers: a good 3.1 beats a badly placed 7.1.",
           "l_n": ["“9.2” on a receiver usually means nine amplifier channels and two subwoofer sockets. Two sockets can carry the same signal; they do not add a second bass channel to the film.", "Decoding is not powering. A receiver can decode 11 channels and have amplifiers for 9; the other two need an external amplifier and pre-outs.", "Height channels are the third number. 7.1.2 and 9.1 both use nine amplifier channels and are different layouts."], "rec": ["Layout", "Ear height", "Bass", "Height", "Amplifier channels", "Needs"], "need": {"2.0": "space either side of the TV", "2.1": "a place for one subwoofer", "3.1": "a place under or over the TV", "5.1": "a place at both sides of the sofa", "7.1": "a metre or more behind the sofa", "9.1": "space between front and side speakers; few receivers", "5.1.2": "ceiling, high wall or up-firing speakers", "7.1.4": "all of the above and four height positions"}},
    "es": {"h1": "Asesor de audio: montar, mejorar, comprobar, arreglar, comparar", "title": "Asesor de audio: monta, mejora, comprueba y arregla tu sonido", "meta": "Asesor de audio gratis: sistemas para tu salón y presupuesto, compatibilidad y cables, arreglos paso a paso y comparador, con fuente en cada dato. Sin registro.",
           "lead": "¿Qué quieres hacer? Sin registro, sin publicidad en los resultados y con la fuente junto a cada dato.", "ex": "Ejemplo", "start": "Empezar", "old": "Buscador rápido de cables: origen, destino, presupuesto", "oldp": "El buscador original con DAC y amplificadores de AliExpress. Sus enlaces son de afiliado; el asesor de arriba no lleva ninguno.", "help": "Preguntas frecuentes", "all": "Todas las herramientas",
           "cat": "Catálogo y fuentes", "layouts": "De 2.0 a 7.1.4, explicado", "ans": "Respuesta corta", "upd": "Comprobado", "by": "Las recomendaciones siguen especificaciones publicadas y reglas escritas. Ninguna comisión cambia el orden y el asesor no lleva enlaces de compra.", "load": "Cargando la herramienta…", "video": "Ver", "src": "Fuentes", "ai": "Vídeo narrado con voz sintética.",
           "c_t": "Catálogo de audio: modelos verificados y fuentes", "c_m": "Todos los modelos que conoce el asesor de audio, con sus fuentes, fecha de comprobación, precios por país y cobertura por marca.", "c_h": "Catálogo de audio y fuentes", "c_p": "{n} modelos de {b} marcas y {f} datos, cada uno con fuente y fecha. {r} modelos tienen datos verificados suficientes para nuestras reglas; los demás están identificados y la herramienta dice qué dato falta. {p} tienen precio de tienda con país, moneda, unidad y fecha. Esto no dice qué parte del mercado cubrimos.",
           "c_br": "Marcas y hasta dónde hemos llegado", "c_brp": "Completa: todos los modelos guardados tienen los datos que piden las reglas. Parcial: algunos. Falta: aún sin registros. El estado se calcula con los registros en cada publicación.", "c_brc": ["Marca", "Estado", "Modelos", "Listos para comprobar", "Con precio"], "c_st": {"full": "completa", "partial": "parcial", "missing": "falta"},
           "c_miss": "Aún sin registros: {m}. Puedes escribir tú cualquier modelo que falte.", "c_why": {"terms": "las condiciones del fabricante no permiten la lectura automática o la reutilización", "down": "no se pudo leer la web del fabricante", "": "aún sin fuente adecuada"},
           "c_rev": "Reseñas: en algunos modelos enlazamos mediciones independientes y análisis profesionales. No copiamos textos, notas ni cifras, porque sus condiciones no lo permiten. Opiniones de propietarios: no hay información suficiente; no hemos encontrado una fuente que permita resumirlas.", "c_q": "Cómo se actualiza: cada dos meses, un proceso en la nube revisa las fuentes y una revisión aparte completa datos, precios y modelos nuevos. Si un registro falla, se aparta y sigue publicada la última versión buena.", "c_cols": ["Modelo", "Tipo", "Datos", "Precio guardado", "Fuentes"], "c_old": "modelo anterior", "none": "ninguno",
           "e_t": "Añade a tu web el comprobador de amplificador y altavoces", "e_m": "Comprobador de compatibilidad de audio gratis para insertar: copia un iframe. Sin enlace obligatorio y sin rastrear a tus lectores.", "e_h": "Inserta el comprobador de compatibilidad", "e_p": "Copia el código y pégalo en una página o entrada que acepte HTML. Es gratis, no pide cuenta y no exigimos ningún enlace. El marco incluye una línea visible que abre la herramienta completa.", "e_c": "Copiar código", "e_d": "Demostración", "open": "Abrir el asesor de audio completo",
           "l_t": "2.0, 2.1, 5.1, 7.1.4: qué añade cada configuración", "l_m": "Altavoces a la altura del oído, canal de graves y canales de altura con dibujos, y qué descodifica tu receptor frente a lo que puede alimentar.", "l_h": "De 2.0 a 7.1.4: qué añade cada configuración", "l_s": "El primer número son los altavoces a la altura del oído, el segundo el canal de graves y el tercero los altavoces por encima de ti. Sube solo si tienes sitio para los altavoces extra: un buen 3.1 vale más que un 7.1 mal colocado.",
           "l_n": ["«9.2» en un receptor suele indicar nueve canales de amplificación y dos tomas de subwoofer. Las dos tomas pueden llevar la misma señal; no añaden un segundo canal de graves a la película.", "Descodificar no es alimentar. Un receptor puede descodificar 11 canales y tener amplificadores para 9; los otros dos piden un amplificador externo y salidas previas.", "Los canales de altura son el tercer número. 7.1.2 y 9.1 usan nueve canales de amplificación y son configuraciones distintas."], "rec": ["Configuración", "Oído", "Graves", "Altura", "Canales de amplificación", "Necesita"], "need": {"2.0": "sitio a cada lado de la tele", "2.1": "sitio para un subwoofer", "3.1": "sitio debajo o encima de la tele", "5.1": "sitio a los dos lados del sofá", "7.1": "un metro o más detrás del sofá", "9.1": "espacio entre frontales y laterales; pocos receptores", "5.1.2": "techo, pared alta o altavoces de rebote", "7.1.4": "todo lo anterior y cuatro puntos de altura"}},
}
SLUGS = {"catalog": {"en": "catalogue", "es": "catalogo"}, "embed": {"en": "embed", "es": "insertar"}, "layouts": {"en": "speaker-layouts", "es": "configuraciones-de-altavoces"}}
LAY = [("2.0", 2, 0, 0), ("2.1", 2, 1, 0), ("3.1", 3, 1, 0), ("5.1", 5, 1, 0), ("7.1", 7, 1, 0), ("9.1", 9, 1, 0), ("5.1.2", 5, 1, 2), ("7.1.4", 7, 1, 4)]
CSS = """<style>#ga,.gp{--ga:#14766b;--dc:var(--card);--di:var(--ink)}@media(prefers-color-scheme:dark){#ga,.gp{--ga:#3fbfae}}
.gh{background:linear-gradient(135deg,#0d1b2a,#14766b);color:#fff;padding:22px 20px;border-radius:14px;margin:14px 0}.gh h1{margin:0 0 6px;font-size:clamp(1.35rem,4.6vw,2rem);line-height:1.2}.gh p{margin:0;color:#fff}
#ga h3{margin:0 0 8px;font-size:1.12rem}#ga h4{margin:14px 0 4px}#ga button,.gbtn{font:inherit;cursor:pointer;color:inherit;border:1px solid var(--line);background:var(--card);border-radius:12px;padding:10px 14px;min-height:44px}
#ga .tabs5{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:10px;margin:14px 0}#ga .tabs5 button{text-align:start}#ga .tabs5 b,#ga .tabs5 small{display:block}#ga .tabs5 small{color:var(--muted);margin-top:2px}
#ga button[aria-pressed=true]{background:#14766b;border-color:#14766b;color:#fff}#ga button[aria-pressed=true] small{color:#e4f3f1}#ga button[aria-pressed=true] svg{--ga:#bff0e8}
#ga .box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin:12px 0}#ga .q{border:0;padding:0;margin:0 0 18px;min-width:0}#ga legend{font-weight:600;margin-bottom:8px;padding:0}
#ga .opt{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch}#ga .opt .em{font-size:1.2rem;margin-inline-end:8px}#ga .opt .pic{display:flex;flex-direction:column;align-items:center;gap:6px;width:138px;text-align:center}
#ga input,#ga select,#ga textarea{font:inherit;color:inherit;background:var(--page);border:1px solid var(--line);border-radius:10px;padding:9px;min-height:44px}#ga input[type=text]{width:min(100%,460px)}#ga input[type=number]{width:120px}#ga input[type=checkbox]{min-height:0}
#ga .num{display:inline-flex;gap:6px;align-items:center}#ga .chosen{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;align-items:center;font-size:.9rem;color:var(--muted)}#ga .warn{color:#b34700;font-weight:600}@media(prefers-color-scheme:dark){#ga .warn{color:#ffb27a}}
#ga details>summary{cursor:pointer;padding:8px 0;font-weight:600}#ga .nl summary{font-weight:400;text-decoration:underline;font-size:.92rem}#ga .man{display:grid;gap:10px;justify-items:start}#ga .man label{display:block}#ga .man input{display:block}#ga .chk{display:flex;flex-wrap:wrap;gap:8px 16px}#ga .chk b{width:100%}#ga .chk input{display:inline}
#ga button:active{transform:scale(.97)}#ga[aria-busy] .out{opacity:.45;transition:opacity .15s}#ga[aria-busy] .go,#ga[aria-busy] .acts button{pointer-events:none;opacity:.7}#ga .calc{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:60;background:#14766b;color:#fff;font-weight:700;border-radius:999px;padding:10px 20px;box-shadow:0 4px 18px rgba(0,0,0,.3)}#ga .calc::before{content:"";display:inline-block;width:14px;height:14px;margin-inline-end:9px;vertical-align:-2px;border:2px solid #fff;border-top-color:transparent;border-radius:50%;animation:gaspin .8s linear infinite}@keyframes gaspin{to{transform:rotate(1turn)}}@media(prefers-reduced-motion:reduce){#ga .calc::before{animation:none}#ga button:active{transform:none}}
#ga .go,.gbtn{background:#cf4a00;border-color:#cf4a00;color:#fff;font-weight:700;padding:13px 26px;border-radius:999px;display:inline-block}#ga .more{margin-bottom:12px}
#ga .bdg{display:inline-block;font-size:.8rem;font-weight:700;border-radius:999px;padding:2px 10px;margin-inline-end:6px;background:#e2e5ea;color:#1b1f26}#ga .bdg.ok{background:#d5f0df;color:#0c5a34}#ga .bdg.cond{background:#fdebc8;color:#6b4300}#ga .bdg.need{background:#d8e8fb;color:#123f70}#ga .bdg.no{background:#fbd9d5;color:#8c1d13}
#ga .fi{list-style:none;padding:0;margin:8px 0}#ga .fi li{padding:8px 0;border-top:1px solid var(--line)}#ga .sl{font-size:.85rem;text-decoration:underline;white-space:nowrap;margin-inline-start:4px}#ga .sub,#ga .note{color:var(--muted)}#ga .note{font-size:.9rem}#ga .tot{font-weight:700;color:var(--ink);font-size:1.08rem}#ga .warnb{border-color:#cf4a00}
#ga .row{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-top:1px solid var(--line);flex-wrap:wrap}#ga .row>div{flex:1 1 220px;min-width:0}#ga .row small{color:var(--muted);margin-inline-start:6px}#ga .row i{display:block;height:6px;border-radius:3px;background:var(--ga);margin-top:6px}#ga .pr input{margin-inline-start:8px;width:176px;font-size:.85rem}
#ga .dia{max-width:440px;margin:14px 0}#ga .dia svg{width:100%;height:auto}#ga .dia .n{fill:var(--page);stroke:var(--line);stroke-width:2}#ga .dia .t{font-size:17px;font-weight:600;fill:var(--ink)}#ga .dia .s{font-size:14px;fill:var(--muted)}#ga .dia .c{font-size:14px;fill:var(--ink)}
#ga .lays{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr));gap:12px}#ga .ly{display:flex;gap:12px;border:1px solid var(--line);border-radius:12px;padding:10px}#ga .ly>div:first-child{flex:none}#ga .ly small{display:block;color:var(--muted)}#ga .ly p{margin:4px 0}#ga .ly b{margin-inline-end:8px}
#ga .scr,.gscr{overflow-x:auto}#ga table,.gt{border-collapse:collapse;width:100%;font-size:.92rem}#ga th,#ga td,.gt th,.gt td{border-bottom:1px solid var(--line);padding:8px;text-align:start;vertical-align:top}#ga td small{display:block;color:var(--muted)}#ga .tl{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}#ga .tl details{width:100%}#ga .tl textarea{width:100%}
#ga .lvl,#ga .tabsys{display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));grid-auto-flow:column;gap:8px;margin:0 0 18px}#ga .lvl button,#ga .tabsys button{padding:8px 10px;text-align:center}#ga .lvl b,#ga .lvl small,#ga .tabsys b,#ga .tabsys small{display:block}#ga .lvl small,#ga .tabsys small{font-size:.78rem;color:var(--muted)}#ga .tabsys{margin:12px 0}@media(max-width:560px){#ga .lvl small{display:none}#ga .tabsys{grid-auto-flow:row;grid-template-columns:repeat(2,minmax(0,1fr))}}
#ga .opt button b{font-weight:500}#ga .trk{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,230px),1fr))}#ga .trk button{display:flex;gap:8px;text-align:start;align-items:flex-start}#ga .trk small{display:block;color:var(--muted);font-size:.82rem}#ga .trk b{font-weight:700}@media(max-width:560px){#ga .trk{grid-template-columns:repeat(2,minmax(0,1fr))}#ga .trk button{padding:9px}}
#ga .acts{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px}#ga .acts button{border-radius:999px;padding:9px 14px}@media(max-width:560px){#ga .acts{display:grid;grid-template-columns:1fr 1fr}#ga .acts button{border-radius:14px;padding:8px 10px;text-align:start;font-size:.93rem;line-height:1.25}#ga .trk small{display:none}}#ga .lks{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}#ga .lk{min-height:36px;padding:5px 11px;font-size:.86rem;border-radius:999px}#ga .match{background:#14766b;color:#fff}
#ga .last{border:2px solid var(--ga);outline:0}#ga .chg ul{margin:4px 0 10px;padding-inline-start:20px}#ga .up li::marker{content:"+ ";color:#0c8a4a;font-weight:700}#ga .dn li::marker{content:"− ";color:#c4461b;font-weight:700}
#ga .cb{display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 12px;margin:8px 0;font-size:.93rem}#ga .cb i{display:block;width:100%;height:8px;border-radius:4px;background:var(--line);overflow:hidden}#ga .cb u{display:block;height:8px;background:var(--ga)}#ga h5{margin:14px 0 4px;font-size:1rem}
#ga .flex{display:block;margin-top:8px}#ga .flex input,#ga .row input[type=checkbox]{min-height:0;width:auto;margin:0 4px 0 0}#ga .sl2 label{display:grid;grid-template-columns:minmax(0,1fr) minmax(90px,1.2fr) 34px;gap:10px;align-items:center;margin:6px 0}#ga .sl2 input{width:100%;padding:0;accent-color:#14766b}#ga .adv2{border-top:1px solid var(--line);padding-top:12px}#ga .savb{margin:8px 0}
#ga .kinds{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr))}#ga .kinds .pic{width:auto;font-size:.92rem;line-height:1.25}#ga .em.big{font-size:2rem;height:70px;display:flex;align-items:center;margin:0}@media(max-width:560px){#ga .kinds{grid-template-columns:repeat(3,minmax(0,1fr))}#ga .kinds .pic{padding:8px 4px;font-size:.8rem;overflow-wrap:anywhere}#ga .kinds svg{width:74px;height:52px}#ga .kinds .em.big{height:52px}}
#ga .sm button{padding:7px 12px;font-size:.92rem}#ga .ten{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:4px;max-width:520px}#ga .ten button{padding:8px 0;text-align:center}#ga .cnt2{display:flex;gap:18px;flex-wrap:wrap;align-items:center}#ga .cnt2>div{flex:1 1 260px}#ga .pl{margin:0;text-align:center;color:var(--ink);font-size:.9rem}#ga .stp{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:5px 0}#ga .stp>div{display:flex;align-items:center;gap:4px;flex:none}#ga .stp button{width:44px;padding:0}#ga .stp button:disabled{opacity:.4}#ga .stp output{min-width:28px;text-align:center;font-weight:700}
#ga .prt{border:1px solid var(--line);border-radius:12px;padding:2px 12px;margin:8px 0}#ga .prt summary b{margin-inline-end:8px}#ga .prt summary small{color:var(--muted);font-weight:400;margin-inline-end:8px}#ga .ln{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:8px 0}#ga .ln select{max-width:62%}#ga .addp{border-style:dashed;border-color:var(--ga);font-weight:600;max-width:100%;margin:4px 0 16px}#ga .rig .q{margin-top:14px}#ga .gow{margin:4px 0 14px}#ga .gow .note{display:block;margin-top:6px}#ga .ans{border-top:1px solid var(--line);padding:9px 0}#ga .ans>b{display:block;margin-bottom:2px}#ga .ans ul{margin:4px 0;padding-inline-start:20px}#ga .two{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:12px 0}#ga .ndq{border:2px solid var(--ga);border-radius:12px;padding:12px;margin:12px 0}#ga .ndq .q{margin:0}#ga .trade .sec+.sec{margin-inline-start:8px}#ga .fork p{margin:4px 0}
.gp h2{margin:22px 0 8px;font-size:1.2rem}.gp .ga{background:var(--card);border-inline-start:5px solid var(--ga);border-radius:10px;padding:14px 16px;font-size:1.06rem}.gp ol li{margin:0 0 10px}.gp figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px}.gp figure svg{width:100%;height:auto;max-height:340px}.gp figcaption{color:var(--muted);font-size:.92rem}.gfig{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px;margin:14px 0}
.gp a:not(.gbtn),.gl a{text-decoration:underline}.gl{columns:2 280px;padding-inline-start:18px}.gl li{margin-bottom:8px;break-inside:avoid}.gp video{width:100%;max-width:820px;border-radius:12px;background:#000;height:auto}.gp .m{color:var(--muted);font-size:.9rem}.oldf>summary{cursor:pointer;font-weight:700;font-size:1.1rem;padding:14px 0}
</style><style>""" + (ROOT / "webgen" / "audio_ui" / "tool.css").read_text(encoding="utf-8") + "</style>"


def pictures(lang):
    """The drawings in the colours of the section. gear/draw.py itself stays as it is: the finished cards and videos use it."""
    return {k: [(s.replace("#14766b", "var(--ga)").replace("#cf4a00", "#5b7fae"), c) for s, c in v] for k, v in _pictures(lang).items()}


def slug(b):
    return "-".join(re.findall(r"[a-z0-9]+", b.lower()))


def brand_state():
    """{brand: {n, ready, priced, state}} from the records (gear/validate.py). Nothing about coverage is typed by hand."""
    from gear.validate import brands
    return brands(catalog()["items"])


def missing():
    """Brands a visitor can ask for: wanted ones without a record, then other known makers."""
    from gear.validate import plan
    st = brand_state()
    have = {slug(b) for b, x in st.items() if x["n"]}
    return [b for b in [*(b for b, x in st.items() if not x["n"]), *plan()["watch"]] if slug(b) not in have]


def thin_ids():
    """Models on file that cannot be matched yet. Picking one is counted (/ev/want-<id>), so the next update starts with what people ask for."""
    from gear.validate import ready
    return "~" + "~".join(i["id"] for i in catalog()["items"] if not ready(i) and i.get("status") != "quarantine") + "~"


def catalog():
    return json.loads((ROOT / "gear" / "catalog.json").read_text(encoding="utf-8"))


def reviews():
    """Links to independent measurements and reviews. Address, name and kind only: no text, score or number of theirs is stored."""
    return json.loads((ROOT / "gear" / "reviews.json").read_text(encoding="utf-8"))


def ver():
    return hashlib.sha1(b"".join((ROOT / "gear" / x).read_bytes() for x in ("engine.js", "i18n.js", "icons.js", "app.js", "catalog.json", "reviews.json"))).hexdigest()[:8]


def url(lang, kind, key=""):
    if kind == "route":
        return f"/{lang}/audio/{ROUTES[key][lang][0]}"
    if kind == "topic":
        return f"/{lang}/audio/{TOPICS[key][lang]['slug']}"
    return f"/{lang}/audio/{SLUGS[kind][lang]}"


def stamped(x):
    """During a deploy a server can answer the new address with the old file, and browsers keep it (seen live 29.12.2026: new screens, old sentences).
    Every file carries its version; the app compares them with the address it was loaded from and fetches a wrong one once more."""
    v, s = ver(), (ROOT / "gear" / x).read_text(encoding="utf-8")
    if x != "app.js":
        return s + f';self.GearV=self.GearV||{{}};self.GearV["{x}"]="{v}";\n'
    return ('(function(){var me=document.currentScript,want=((me&&me.src||"").match(/[?&]v=(\\w+)/)||[])[1],V=self.GearV||{},mine="' + v + '",bad=[];'
            'if(want&&!self.GearTry){["engine.js","i18n.js"].forEach(function(f){if(V[f]!==want)bad.push(f)});if(mine!==want||bad.length)bad.push("app.js")}'
            'if(bad.length){self.GearTry=1;bad.forEach(function(f){var s=document.createElement("script");s.async=false;s.src="/gear/"+f+"?v="+want+"&fresh="+Date.now();document.head.appendChild(s)});return}\n'
            + s + "\n})();\n")


# The form is drawn by script. Until it stands, its place is kept, so nothing below jumps (Ash, 29.12.2026).
# Heights measured at 360, 390, 430, 600, 768, 1024 and 1280 px; gear/tests/ui.py fails when a page moves again.
HOLD = {"amp": (960, 916, 892, 726, 754, 740, 729), "": (650, 618, 574, 508, 520, 450, 436), "build": (976, 950, 932, 832, 750, 663, 663), "upgrade": (1176, 1160, 1144, 1070, 1047, 886, 849),
        "check": (846, 846, 846, 769, 797, 797, 797), "fix": (820, 770, 770, 610, 451, 391, 361), "compare": (784, 759, 759, 734, 762, 440, 440)}


def hold(route):
    at, h = (0, 380, 420, 560, 700, 1000, 1200), HOLD[route]
    return "<style>" + "".join((f"@media(min-width:{w}px)" + "{" if w else "") + f"#ga:not([data-ready]){{min-height:{x}px}}" + ("}" if w else "") for w, x in zip(at, h)) + "</style>"


def scripts():
    v = ver()
    return f'<link rel="preload" as="fetch" crossorigin href="/gear/catalog.json?v={v}">' + "".join(f'<script src="/gear/{x}?v={v}" defer></script>' for x in ("engine.js", "i18n.js", "icons.js", "app.js"))


def root(lang, rate, route=""):
    st, miss = brand_state(), missing()
    fx = json.loads((ROOT / "data" / "fx.json").read_text(encoding="utf-8"))
    cfg = {"fx": {"EUR": rate, "GBP": fx.get("GBP", 0)}, "d": catalog()["imported"], "data": f"/gear/catalog.json?v={ver()}", "miss": [*sorted(set(miss), key=str.lower), "Other"], "check": url(lang, "route", "check"), "up": url(lang, "route", "upgrade"), "amp": url(lang, "route", "amp"), "eq": url(lang, "topic", "roomeq"), "mains": url(lang, "topic", "mains"),
           "thin": thin_ids(), "brands": [[slug(b), 1] for b, x in st.items() if x["n"]] + [[slug(b), 0] for b in dict.fromkeys(miss)]}
    return hold(route) + f'<div id="ga" data-route="{route}" data-cfg="{e(json.dumps(cfg))}"><p>{e(T[lang]["load"])}</p></div>'


def _links(lang, skip=""):
    t = T[lang]
    q = "".join(f'<li><a href="{url(lang, "topic", k)}">{e(v[lang]["h1"])}</a></li>' for k, v in TOPICS.items() if k != skip)
    r = "".join(f'<li><a href="{url(lang, "route", k)}">{e(v[lang][1])}</a></li>' for k, v in ROUTES.items() if k != skip)
    x = "".join(f'<li><a href="{url(lang, k)}">{e(n)}</a></li>' for k, n in (("layouts", t["layouts"]), ("catalog", t["cat"]), ("embed", t["e_h"])) if k != skip)
    return f'<section class="gp" id="guides"><h2>{e(t["help"])}</h2><ul class="gl">{q}</ul><h2>{e(t["all"])}</h2><ul class="gl">{r}{x}</ul></section>'


def setup_body(lang, rate, old):
    """New advisor first, the 22.12 finder complete below it. An old link (?de=) shows the finder first."""
    t = T[lang]
    old = old.replace("<h1>", "<h2>", 1).replace("</h1>", "</h2>", 1)
    return (CSS + f'<div id="adv">{AU.hero(lang, t["h1"])}{root(lang, rate)}{AU.trust(lang)}<p class="note">{e(t["by"])}</p></div>'
            f'<details class="shopz" id="oldf"><summary>{e(t["old"])}<small>{e(AU.W[lang]["tag"])}</small></summary><p id="finder">{e(t["oldp"])}</p>{old}</details>' + _links(lang) + scripts()
            + '<script>(function(){var o=document.getElementById("oldf"),n=document.getElementById("adv");if(/[?&](de|a|p)=/.test(location.search)&&!/[?&]r=/.test(location.search)){o.open=true;n.parentNode.insertBefore(o,n)}if(location.hash==="#finder")o.open=true})()</script>')


def route_body(lang, rate, r):
    t, v = T[lang], ROUTES[r][lang]
    return CSS + f'<section class="gh"><h1>{e(v[1])}</h1><p>{e(v[2])}</p></section>{root(lang, rate, r)}<p class="exm"><b>{e(t["ex"])}:</b> {e(v[3])}</p><p class="note">{e(t["by"])}</p>' + _links(lang, r) + scripts()


def media(lang, key):
    d = ROOT / "gear_media"
    m = d / "index.json"
    return [x for x in (json.loads(m.read_text(encoding="utf-8")) if m.exists() else []) if x["lang"] == lang and x["topic"] == key and (d / x["file"]).exists()]


def shorts_html(lang, key):
    xs = [x for x in media(lang, key) if x["format"] == "short"][-6:]
    if not xs:
        return ""
    v = "".join(f'<figure style="max-width:300px"><video controls preload="none" playsinline width="1080" height="1920" poster="/gear/media/{x["poster"]}" src="/gear/media/{x["file"]}"></video><figcaption>{e(x["title"])}</figcaption></figure>' for x in xs)
    return f'<h2>{e(T[lang]["video"])}</h2><div class="gfig" style="justify-content:start;grid-template-columns:repeat(auto-fill,minmax(220px,300px))">{v}</div><p class="m">{e(T[lang]["ai"])}</p>'


def video_html(lang, key):
    x = next((x for x in media(lang, key) if x["format"] == "long"), None)
    if not x:
        return ""
    return (f'<h2>{e(T[lang]["video"])}: {e(x["title"])}</h2><video controls preload="none" playsinline width="1280" height="720" poster="/gear/media/{x["poster"]}"><source src="/gear/media/{x["file"]}" type="video/mp4">'
            f'<track kind="captions" src="/gear/media/{x["vtt"]}" srclang="{lang}" label="{"Español" if lang == "es" else "English"}"></video><p class="m">{e(T[lang]["ai"])}</p>')


def tool_link(lang, key, extra=""):
    return f'{url(lang, "route", TOPICS[key]["route"])}' + (f'?{TOPICS[key]["q"]}' if TOPICS[key]["q"] else "") + extra


def _examples(lang):
    """Two worked pairs, computed at build time by the same engine as the tool."""
    import subprocess
    js = "const E=require('./gear/engine.js'),T=require('./gear/i18n.js'),c=require('./gear/catalog.json'),L=process.argv[1],g=i=>c.items.find(x=>x.id===i);" \
         "console.log(JSON.stringify([['denon-pma-600ne','polk-audio-t15'],['marantz-model-60n','svs-ultra-bookshelf']].map(p=>{const a=g(p[0]),s=g(p[1]);if(!a||!s)return null;const r=E.drive(a,s,3,'mid');return {a:a.brand+' '+a.model,s:s.brand+' '+s.model,l:r.findings.filter(x=>/^(z_|level)/.test(x.code)).map(x=>{const d=Object.assign({},x.data);d.z=d.z?d.z+' Ω':'';d.zm=d.zm?(L=='es'?', mínimo ':', minimum ')+d.zm+' Ω':'';return T.fill(T[L].code[x.code],d)}),u:[a.src[0].u,s.src[0].u]}}).filter(Boolean)))"
    try:
        return json.loads(subprocess.run(["node", "-e", js, lang], capture_output=True, text=True, cwd=ROOT, timeout=30, check=True).stdout)
    except Exception as x:   # the page stays correct without the examples
        print("gear examples skipped:", str(x)[:200])
        return []


MAINS_ES = [("the maker's manual", "el manual del fabricante"), (" only in ", " solo en "), ("European version", "versión europea"), ("UK version", "versión británica"), ("US version", "versión de EE. UU."), ("depending on the country", "según el país"), ("version, not automatic", "según la versión, no automático"),
            ("versions", "según la versión"), ("version", "según la versión"), ("when set accordingly", "si se ajusta"), ("changed only by a Naim service centre", "solo lo cambia un servicio técnico de Naim"), ("changed only by ATC", "solo lo cambia ATC"), ("external supply", "fuente externa"), ("automatic", "automático"),
            ("set at the factory", "ajustado en fábrica"), ("set internally", "ajuste interno"), ("selector behind the panel", "selector tras la tapa"), ("switch", "interruptor"), ("as an option", "como opción"), ("North America", "Norteamérica"), ("Europe", "Europa"), ("US, Canada", "EE. UU., Canadá"), ("(UK", "(Reino Unido"), ("(US)", "(EE. UU.)"), ("(EU)", "(UE)"), (" or ", " o "), ("extra", "extra")]


def es_mains(x):
    for a, b in MAINS_ES:
        x = x.replace(a, b)
    return x


def topic_table(lang, key):
    """Our own data as a table: mains per model, room correction per model. Empty for the other topics."""
    v = TOPICS[key][lang]
    if "table" not in v:
        return ""
    k, rows = {"mains": "mains", "roomeq": "eq"}[key], ""
    for p in sorted((p for p in catalog()["items"] if k in p["f"] and p.get("status") != "quarantine"), key=lambda p: (p["brand"].lower(), p["model"].lower())):
        x, s = p["f"][k], p["src"][p["f"][k].get("s", 0)]
        paid = [z for z in x["v"] if "(paid" in z] if k == "eq" else []
        a, b = (v["kinds"][x["v"]], es_mains(x.get("c") or "") if lang == "es" else x.get("c") or "") if k == "mains" else (", ".join(z for z in x["v"] if z not in paid) or "–", ", ".join(re.sub(r" \(paid.*", "", z) for z in paid) or "–")
        rows += f'<tr><td>{e(p["brand"])} {e(p["model"])}</td><td>{e(a)}</td><td>{e(b)}</td><td><a href="{e(s["u"])}" rel="noopener nofollow">{e(s["u"].split("/")[2].removeprefix("www."))}</a>, {s["d"]}</td></tr>'
    return f'<h2>{e(v["table"])}</h2><p>{e(v["tp"])}</p><div class="gscr"><table class="gt"><thead><tr>{"".join(f"<th>{e(h)}</th>" for h in v["th"])}</tr></thead><tbody>{rows}</tbody></table></div>'


def tabs(lang, key):
    """Small tables written for one topic (30.12.2026): v["tabs"] = [heading, note, columns, rows]."""
    return "".join(f'<h2>{e(h)}</h2>' + (f"<p>{e(n)}</p>" if n else "") + '<div class="gscr"><table class="gt"><thead><tr>' + "".join(f'<th scope="col">{e(c)}</th>' for c in cols) + "</tr></thead><tbody>"
                   + "".join(f'<tr><th scope="row">{e(r[0])}</th>' + "".join(f"<td>{e(x)}</td>" for x in r[1:]) + "</tr>" for r in rows) + "</tbody></table></div>" for h, n, cols, rows in TOPICS[key][lang].get("tabs", []))


def topic_body(lang, key):
    t, v = T[lang], TOPICS[key][lang]
    figs = "".join(f"<figure>{s}<figcaption>{e(c)}</figcaption></figure>" for s, c in pictures(lang)[key])
    steps = "".join(f"<li><b>{e(a)}.</b> {e(b)}</li>".replace("?.</b>", "?</b>") for a, b in v["steps"])
    ex = ""
    if key == "ampmatch":
        ex = "".join(f'<h2>{e(t["ex"])}: {e(x["a"])} + {e(x["s"])}, 3 m</h2><p>{e(" ".join(x["l"]))}</p><p class="m">{e(t["src"])}: ' + " · ".join(f'<a href="{e(u)}" rel="noopener nofollow">{e(u.split("/")[2])}</a>' for u in x["u"]) + "</p>" for x in _examples(lang))
    src = "".join(f'<li><a href="{e(u)}" rel="noopener">{e(n)}</a></li>' for n, u in TOPICS[key]["src"])
    return (CSS + f'<article class="gp"><section class="gh"><h1>{e(v["h1"])}</h1></section><p class="ga"><b>{e(t["ans"])}:</b> {e(v["short"])}</p>'
            f'<p><a class="gbtn" href="{tool_link(lang, key).replace("&", "&amp;")}">{e(v["cta"])}</a></p>{tabs(lang, key)}<div class="gfig">{figs}</div>'
            f'<h2>{e(v["steps_h"])}</h2><ol>{steps}</ol>{ex}<h2>{e(v["more_h"])}</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in v["more"])}</ul>{topic_table(lang, key)}{video_html(lang, key) or shorts_html(lang, key)}'
            + (f'<h2>{e(t["src"])}</h2><ul>{src}</ul>' if src else "") + f'<p class="m">{e(t["upd"])}: {TOPICS[key].get("d", "2026-12-28")}. {e(t["by"])}</p></article>' + _links(lang, key))


def layouts_body(lang):
    t = T[lang]
    rows = "".join(f"<tr><th>{n}</th><td>{a}</td><td>{b}</td><td>{h}</td><td>{a + h}</td><td>{e(t['need'][n])}</td></tr>" for n, a, b, h in LAY)
    figs = "".join(f"<figure>{s}<figcaption>{e(c)}</figcaption></figure>" for s, c in pictures(lang)["sofa51"])
    return (CSS + f'<article class="gp"><section class="gh"><h1>{e(t["l_h"])}</h1></section><p class="ga">{e(t["l_s"])}</p><div class="gscr"><table class="gt"><thead><tr>{"".join(f"<th>{e(x)}</th>" for x in t["rec"])}</tr></thead><tbody>{rows}</tbody></table></div>'
            f'<ul>{"".join(f"<li>{e(x)}</li>" for x in t["l_n"])}</ul><div class="gfig">{figs}</div><p><a class="gbtn" href="{url(lang, "route", "build")}">{e(ROUTES["build"][lang][1])}</a></p>'
            f'<h2>{e(t["src"])}</h2><ul>{"".join(f"<li><a href=\'{e(u)}\' rel=\'noopener\'>{e(n)}</a></li>" for n, u in TOPICS["sofa51"]["src"])}</ul></article>' + _links(lang, "layouts"))


TYPES = {"en": {"speaker": "Speakers", "amp": "Amplifiers", "sub": "Subwoofers", "avr": "AV receivers", "soundbar": "Soundbars", "dac": "DACs", "streamer": "Streamers", "phono": "Phono preamps", "active": "Active speakers", "tv": "TVs", "turntable": "Turntables", "cartridge": "Cartridges", "headphone": "Headphones", "projector": "Projectors", "player": "Media players", "calib": "Measuring and correction"},
         "es": {"speaker": "Altavoces", "amp": "Amplificadores", "sub": "Subwoofers", "avr": "Receptores AV", "soundbar": "Barras de sonido", "dac": "DAC", "streamer": "Reproductores en red", "phono": "Previos de phono", "active": "Altavoces activos", "tv": "Teles", "turntable": "Tocadiscos", "cartridge": "Cápsulas", "headphone": "Auriculares", "projector": "Proyectores", "player": "Reproductores multimedia", "calib": "Medición y corrección"}}


def catalog_body(lang):
    from gear.validate import coverage
    t, c = T[lang], catalog()
    items = [p for p in c["items"] if p.get("status") != "quarantine"]
    cov = coverage(c["items"])
    by = {}
    for p in items:
        by.setdefault(p["type"], []).append(p)
    out = ""
    for k in TYPES[lang]:
        ps = sorted(by.get(k, []), key=lambda p: (p["brand"].lower(), p["model"].lower()))
        if not ps:
            continue
        rows = ""
        for p in ps:
            f = p["f"]
            pr = " / ".join(f'{f[x]["v"]:,.10g} {f[x].get("u", "")} {f[x]["c"]} ({f[x].get("m", "")}, {p["src"][f[x].get("s", 0)]["d"]})' for x in ("price", "price_eu", "price_uk") if x in f) or t["none"]
            src = " · ".join(f'<a href="{e(s["u"])}" rel="noopener nofollow">{e(s["u"].split("/")[2].removeprefix("www."))}</a>' for s in p["src"])
            rows += f'<tr><td>{e(p["brand"])} {e(p["model"])}{" (" + e(t["c_old"]) + ")" if p.get("old") else ""}</td><td>{len(f)}</td><td>{e(pr)}</td><td>{src}</td></tr>'
        h = t["c_cols"]
        out += f'<details class="oldf"><summary>{e(TYPES[lang][k])} ({len(ps)})</summary><div class="gscr"><table class="gt"><thead><tr><th>{e(h[0])}</th><th>{e(h[2])}</th><th>{e(h[3])}</th><th>{e(h[4])}</th></tr></thead><tbody>{rows}</tbody></table></div></details>'
    st, why = brand_state(), json.loads((ROOT / "gear" / "coverage.json").read_text(encoding="utf-8"))["why"]
    gone = {}
    for b, x in st.items():
        if not x["n"]:
            gone.setdefault(why.get(b, ""), []).append(b)
    miss = "; ".join(f'{", ".join(v)} ({t["c_why"][k]})' for k, v in gone.items())
    br = "".join(f'<tr><td>{e(b)}</td><td>{e(t["c_st"][x["state"]])}</td><td>{x["n"]}</td><td>{x["ready"]}</td><td>{x["priced"]}</td></tr>' for b, x in st.items())
    tb = f'<h2>{e(t["c_br"])}</h2><p>{e(t["c_brp"])}</p><details class="oldf"><summary>{e(t["c_br"])} ({sum(x["n"] > 0 for x in st.values())})</summary><div class="gscr"><table class="gt" id="cov"><thead><tr>{"".join(f"<th>{e(x)}</th>" for x in t["c_brc"])}</tr></thead><tbody>{br}</tbody></table></div></details>'
    return (CSS + f'<article class="gp"><section class="gh"><h1>{e(t["c_h"])}</h1></section><p class="ga">{e(t["c_p"].format(n=cov["models"], b=cov["brands"], f=cov["fields"], r=cov["ready"], p=cov["priced"]))}</p>'
            + (f'<p>{e(t["c_miss"].format(m=miss))}</p>' if miss else "") + f'<p>{e(t["c_rev"])}</p><p>{e(t["c_q"])}</p>{tb}{out}</article>' + _links(lang, "catalog"))


def embed_code(lang):
    return f'<iframe src="{BASE}/{lang}/audio/widget" width="100%" height="760" style="border:0" loading="lazy" title="{"Comprobador de audio" if lang == "es" else "Audio compatibility checker"}"></iframe>'


def embed_body(lang):
    t = T[lang]
    return (CSS + f'<article class="gp"><section class="gh"><h1>{e(t["e_h"])}</h1></section><p>{e(t["e_p"])}</p><p><textarea id="gec" rows="4" readonly style="width:100%;font:14px monospace;padding:10px">{e(embed_code(lang))}</textarea></p>'
            f'<p><button class="gbtn" type="button" onclick="var x=document.getElementById(\'gec\');x.select();if(navigator.clipboard)navigator.clipboard.writeText(x.value);this.textContent=\'✓\'">{e(t["e_c"])}</button></p><h2>{e(t["e_d"])}</h2><div style="border:1px solid var(--line);border-radius:12px;overflow:hidden">{embed_code(lang).replace(BASE, "")}</div></article>' + _links(lang, "embed"))


def widget_html(lang, rate, css):
    t = T[lang]
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{e(ROUTES["check"][lang][1])}</title>'
            f'<link rel="canonical" href="{BASE}{url(lang, "route", "check")}"><style>{css}</style>{CSS}</head><body style="padding:12px"><h1 style="font-size:1.2rem;margin:0">{e(ROUTES["check"][lang][1])}</h1>{root(lang, rate, "check")}'
            f'<p class="note"><a style="text-decoration:underline" target="_blank" rel="noopener" href="/{lang}/audio-setup?ref=aud_embed">{e(t["open"])} (dealim.net)</a></p>{scripts()}</body></html>')


def feed(lang):
    """Audio-only RSS for Pinterest. Not connected to any account: Ash stopped Pinterest on 20.12.2026."""
    from xml.sax.saxutils import escape as x
    it = ""
    for k, v in TOPICS.items():
        img = ROOT / "gear_media" / f"card-{k}-{lang}.jpg"
        if not img.exists():
            continue
        l = f'{BASE}{url(lang, "topic", k)}'
        it += f'<item><title>{x(v[lang]["h1"])}</title><link>{l}</link><guid isPermaLink="true">{l}</guid><pubDate>Mon, 28 Dec 2026 18:00:00 +0000</pubDate><description>{x(v[lang]["short"])}</description><enclosure url="{BASE}/gear/media/{img.name}" type="image/jpeg" length="{img.stat().st_size}"/></item>'
    return f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{x(T[lang]["h1"])}</title><link>{BASE}/{lang}/audio-setup</link><description>{x(T[lang]["meta"])}</description><language>{lang}</language>{it}</channel></rss>'


def app_schema(lang, name, desc, u):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "description": desc, "inLanguage": lang, "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "url": BASE + u, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}


def art_schema(lang, key):
    v = TOPICS[key][lang]
    s = {"@context": "https://schema.org", "@type": "Article", "headline": v["h1"], "description": v["meta"], "datePublished": TOPICS[key].get("d", "2026-12-28"), "dateModified": TOPICS[key].get("d", "2026-12-28"), "inLanguage": lang, "author": {"@type": "Organization", "name": "dealim.net"}, "mainEntityOfPage": BASE + url(lang, "topic", key)}
    if (ROOT / "gear_media" / f"card-{key}-{lang}.jpg").exists():
        s["image"] = f"{BASE}/gear/media/card-{key}-{lang}.jpg"
    x = next((x for x in media(lang, key) if x["format"] == "long"), None)
    if x:
        s = [s, {"@context": "https://schema.org", "@type": "VideoObject", "name": x["title"], "description": v["meta"], "thumbnailUrl": f'{BASE}/gear/media/{x["poster"]}', "uploadDate": x["made"] + "T12:00:00Z", "duration": f'PT{round(x["seconds"])}S', "contentUrl": f'{BASE}/gear/media/{x["file"]}', "inLanguage": lang}]
    return s


def slot_link(lang, slot):
    """Entry from the DAC guide, the audio category and audio product pages (internal, ?slot=)."""
    a, b = (("Does your amp match your speakers?", "Free check: cables, impedance, loudness at your seat") if lang == "en" else ("¿Tu amplificador encaja con tus altavoces?", "Comprobación gratis: cables, impedancia y volumen en tu asiento"))
    return f'<a class="box" style="display:block;border:2px solid #14766b;border-radius:14px;padding:12px 16px;margin:14px 0" href="{url(lang, "route", "check")}?slot={slot}"><b>{e(a)}</b><br><span>{e(b)} →</span></a>'


HOME = {"en": ("Free audio advisor", "Which speakers, amp or subwoofer fits your room, and what to fix first. No shop links."),
        "es": ("Asesor de audio gratis", "Qué altavoces, amplificador o subwoofer encajan en tu salón y qué arreglar primero. Sin enlaces de tienda."),
        "he": ("מה מחבר את ציוד האודיו שלך?", "כלי חינם: בוחרים מקור ורמקולים ורואים איזה DAC, מגבר וכבל חסרים.")}


def home_link(lang):
    """From the home page of each language to the audio tool (Ash 29.12.2026). Internal, so ?slot=."""
    a, b = HOME[lang]
    return f'<a class="box audio-home" style="display:block;border:2px solid #14766b;border-radius:14px;padding:12px 16px;margin:14px 0" href="/{lang}/audio-setup?slot=home_audio"><b>🎧 {e(a)}</b><br><span>{e(b)}</span></a>'


def build(out, lang, page, rate, css):
    """Writes everything under /{lang}/audio/ and returns the sitemap paths."""
    d = out / lang / "audio"
    d.mkdir(parents=True, exist_ok=True)
    urls = []

    def put(kind, key, title, desc, body, schema, og=""):
        p = {l: url(l, kind, key) + ".html" for l in LANGS2}
        alts = {**p, "he": "/he/audio-setup.html"}
        (out / p[lang][1:]).write_text(page(lang, p[lang], f"{title} | dealim.net", desc, body, alt_paths=alts, active="audio", focus=("audio",), schema=schema, no_he=True,
                                            og_image=og or f"{BASE}/{lang}/audio-setup.png"), encoding="utf-8")
        urls.append(p[lang])

    for r, v in ROUTES.items():
        put("route", r, v[lang][1], v[lang][2], route_body(lang, rate, r), app_schema(lang, v[lang][1], v[lang][2], url(lang, "route", r)))
    for k, v in TOPICS.items():
        c = f"card-{k}-{lang}.jpg"
        put("topic", k, v[lang]["title"], v[lang]["meta"], topic_body(lang, k), art_schema(lang, k), f"{BASE}/gear/media/{c}" if (ROOT / "gear_media" / c).exists() else "")
    t = T[lang]
    put("layouts", "", t["l_t"], t["l_m"], layouts_body(lang), None)
    put("catalog", "", t["c_t"], t["c_m"], catalog_body(lang), None)
    put("embed", "", t["e_t"], t["e_m"], embed_body(lang), None)
    (d / "widget.html").write_text(widget_html(lang, rate, css), encoding="utf-8")
    (d / "feed.xml").write_text(feed(lang), encoding="utf-8")
    ev = out / "ev"
    ev.mkdir(exist_ok=True)
    for r in ROUTES:
        for x in ("start", "done", "better", "share", "shared", "rig", "deals", *(("fork", "trade", "rec", "tweak", "lock", "save", "cmp", *(f"tw-{a}" for a in ACTS)) if r == "build" else ("rec",) if r == "amp" else ())):   # one page view = one event, no cookie, no id
            (ev / f"{lang}-{r}-{x}.html").write_text(f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>{lang} {r} {x}</title>', encoding="utf-8")
    (ev / "src").mkdir(exist_ok=True)     # steps by channel, apart from the events above: filter "path starts with /ev/src/"
    for r in ("hub", *ROUTES):
        for c in re.search(r'var CHANNELS = "([^"]+)"', (ROOT / "gear" / "app.js").read_text(encoding="utf-8"))[1].split():
            for x in ("visit",) if r == "hub" else ("visit", "start", "done"):
                (ev / "src" / f"{lang}-{r}-{c}-{x}.html").write_text(f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>src {lang} {r} {c} {x}</title>', encoding="utf-8")
    want = [f"gap-{slug(b)}" for b, x in brand_state().items() if x["n"]] + [f"miss-{slug(b)}" for b in missing()] + ["miss-other"] + [f"want-{i}" for i in thin_ids().strip("~").split("~")]
    for n in want:           # demand for missing models: brand only, one page view per request, nothing typed is sent
        (ev / f"{n}.html").write_text(f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>{n}</title>', encoding="utf-8")
    g = out / "gear"
    if lang == "en":
        g.mkdir(exist_ok=True)
        shutil.copy(ROOT / "gear" / "catalog.json", g / "catalog.json")
        for x in ("engine.js", "i18n.js", "icons.js", "app.js"):
            (g / x).write_text(stamped(x), encoding="utf-8")
        (g / "catalog.json").write_text(json.dumps({**catalog(), "reviews": reviews()}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        if (ROOT / "gear_media").exists():
            shutil.copytree(ROOT / "gear_media", g / "media", dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.txt", "*.srt"))
    return urls


def llms():
    r = "".join(f"- [{ROUTES[k]['en'][1]}]({BASE}{url('en', 'route', k)}), [ES]({BASE}{url('es', 'route', k)}): {ROUTES[k]['en'][2]}\n" for k in ROUTES)
    q = "".join(f"- [{v['en']['h1']}]({BASE}{url('en', 'topic', k)}), [ES]({BASE}{url('es', 'topic', k)})\n" for k, v in TOPICS.items())
    return f"## Audio advisor (neutral, no buy links, a source for every fact)\n{r}{q}- [Speaker layouts 2.0 to 7.1.4]({BASE}{url('en', 'layouts')}), [Catalogue and sources]({BASE}{url('en', 'catalog')})\n\n"
