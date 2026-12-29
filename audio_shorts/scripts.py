"""Scripts of the shorts, English and Spanish side by side. T(en, es) = the two languages.
Scene kinds (k): hook, tool (the real advisor in a phone), draw (room / meter / chain / vs / list), end.
say = spoken sentences; {spoken|written} when the caption should show something else. *word* = yellow.
do  = steps on the phone: [step, moment, ...]. Moment 1.5 = in the middle of the second sentence of that scene.
     tap / type / see (camera) / cut (camera, no move) / ring / unring / open / load / must (words that have to be on the screen)
q   = answers the tool starts with (same letters as in its address). Everything needed to repeat a result is here."""


def T(en, es):
    return {"en": en, "es": es}


ADDR = T("dealim.net/en/audio-setup", "dealim.net/es/audio-setup")
SUB = T("Free. No sign-up.", "Gratis y sin registro.")
NET = T("{dealim dot net|dealim.net}", "{dealim punto net|dealim.net}")
GO = "#ga .go"
ANS = "#ga .adv3"                                     # the answer card of "Improve what I have"
CASH = T("text:Cost of the upgrade only", "text:Coste solo de la mejora")
TOT = "text:Total:"
NOTE = T("Shop prices read 28–29 Dec 2026", "Precios de tienda leídos el 28 y 29 dic. 2026")
NOTE2 = T("Shop prices read 28–29 Dec 2026. ≈ = converted estimate", "Precios leídos el 28 y 29 dic. 2026. ≈ = estimado")
S = {}
PAGE = {k: T(f"/en/audio/{k}", f"/es/audio/{v}") for k, v in {
    "build-a-system": "montar-un-sistema", "upgrade": "mejorar-mi-equipo", "compare": "comparar", "check-compatibility": "comprobar-compatibilidad", "speaker-layouts": "configuraciones-de-altavoces",
    "fix-sound-problem": "resolver-problema-de-sonido", "can-my-amp-drive-my-speakers": "puede-mi-amplificador-con-mis-altavoces", "why-does-my-bass-sound-boomy": "por-que-retumban-los-graves",
    "5-1-with-sofa-against-the-wall": "5-1-con-el-sofa-contra-la-pared", "cant-hear-dialogue-on-tv": "no-entiendo-los-dialogos-de-la-tele", "can-i-use-120v-amplifier-in-europe": "usar-amplificador-120v-en-europa"}.items()}


def B(q, v):
    return f'#ga [data-q={q}] button[data-v="{v}"]'


def end(en, es, say_en, say_es, **k):
    return {"k": "end", "big": T(en, es), "say": [T(f"{say_en} {NET['en']}.", f"{say_es} {NET['es']}.")], **k}


# our own plan drawing: where things stand (900 x 860)
WALL, FREE = {"x": 450, "y": 742}, {"x": 450, "y": 600}
FRONT = [{"l": "L", "x": 285, "y": 165}, {"l": "R", "x": 615, "y": 165}]
CEN = {"l": "C", "x": 450, "y": 170}

S["budget"] = {
 "title": T("£500 or £2,000 home cinema: what changes?", "Cine en casa con 500 € o con 2000 €: ¿qué cambia?"),
 "q": T("r=build&co=GB&c=GBP", "r=build&co=ES"),
 "scenes": [
  {"k": "hook", "big": T("Home cinema:\n*£500*\nor *£2,000*?", "Cine en casa:\n¿*500 €*\no *2000 €*?"), "fs": 140, "emoji": "🍿", "ey": 880, "es": 330,
   "say": [T("Five hundred pounds, or two thousand, for a home cinema?", "¿Quinientos euros o dos mil para un cine en casa?")]},
  {"k": "tool", "head": T("Films, with *£500*", "Cine, con *500 €*"),
   "say": [T("I ask for films, and type five hundred.", "Pido cine, y escribo quinientos.")],
   "do": [["cut", None, "#ga [data-q=goal]", 1, "top"], ["tap", .3, B("goal", "movies")], ["type", .95, "#ga [data-q=budget] input", "500"]]},
  {"k": "tool", "head": T("It spends *£167*.\nNot £500.", "Gasta *200 €*.\nNo 500 €."),
   "say": [T("It picks one soundbar, for about a hundred and seventy.", "Elige una sola barra de sonido, de doscientos euros."), T("It doesn't try to spend the rest.", "No intenta gastar el resto.")],
   "do": [["tap", .05, GO], ["see", .22, "#ga .sys", 1, "top"], ["must", .3, "JBL Bar 2.0 All-in-One MK2", T("Total: ≈ £167 (estimate)", "Total: 200 €")], ["see", .85, TOT, 1.3], ["ring", 1.0, TOT], ["unring", 1.95]]},
  {"k": "tool", "head": T("Now *£2,000*", "Ahora, *2000 €*"),
   "say": [T("Now two thousand.", "Ahora, dos mil."), T("Receiver, front speakers, a centre for voices, and a subwoofer.", "Receptor, altavoces frontales, un central para las voces, y un subwoofer.")],
   "do": [["type", .5, "#ga [data-q=budget] input", "2000"], ["see", 1.0, "#ga .sys", 1, "top"], ["must", 1.1, "Denon", T("Total: £1,296", "Total: ≈ 1423 € (estimado)")], ["see", 1.45, TOT, 1.0]]},
  {"k": "draw", "head": T("The real difference", "La diferencia real"), "note": NOTE2,
   "vs": [{"l": T("Budget £500", "Presupuesto 500 €"), "v": T("≈ £167", "200 €"), "s": T("One soundbar", "Una barra de sonido")}, {"l": T("Budget £2,000", "Presupuesto 2000 €"), "v": T("£1,296", "≈ 1423 €"), "s": T("Receiver, 3 speakers, subwoofer", "Receptor, 3 altavoces, subwoofer"), "at": .5}],
   "say": [T("A soundbar, or five separate boxes. And both leave money in your pocket.", "Una barra, o cinco aparatos. Y en los dos casos te sobra dinero.")]},
  end("What would it\npick for *you*?", "¿Qué elegiría\npara *ti*?", "Try your own budget, at", "Prueba con tu presupuesto, en")],
 "post": T("£500 or £2,000 for a home cinema? The tool spent about £167 and £1,296. What would you spend? #hometheater #soundbar #homecinema #audio", "¿500 € o 2000 € para un cine en casa? La herramienta gastó 200 € y unos 1423 €. ¿Tú cuánto gastarías? #cineencasa #barradesonido #homecinema #audio"),
 "page": PAGE["build-a-system"]}

S["watts"] = {
 "title": T("Is 45 watts enough for your speakers?", "¿Bastan 45 vatios para tus altavoces?"),
 "q": T("r=check&s=line&bx=denon-pma-600ne&sp=polk-audio-monitor-xt20&m=3&co=US", "r=check&s=line&bx=denon-pma-600ne&sp=polk-audio-monitor-xt20&m=3&co=ES"),
 "facts": [["catalogue", "denon-pma-600ne", 3, "mid", [390, 36, 0]], ["drive", "denon-pma-600ne", "polk-audio-monitor-xt20", 3, "mid", [96, 102, 95]], ["drive", "denon-pma-600ne", "polk-audio-monitor-xt20", 4, "high", [93, 101, 102]]],
 "scenes": [
  {"k": "hook", "big": T("Only\n*45 watts.*\nEnough?", "Solo\n*45 vatios.*\n¿Bastan?"), "fs": 168, "art": "wave", "say": [T("Your amp has only forty-five watts. Is that enough?", "Tu amplificador solo tiene cuarenta y cinco vatios. ¿Bastan?")]},
  {"k": "tool", "head": T("Amp + speakers,\n*3 metres* away", "Ampli + altavoces,\na *3 metros*"),
   "say": [T("I check a real pair, at three metres.", "Compruebo una pareja real, a tres metros."), T("Loud enough, even for a lively evening.", "Suena de sobra, incluso con el volumen animado.")],
   "do": [["cut", None, "#ga [data-q=box]", 1.05, "top"], ["see", .6, T("text:Denon PMA-600NE → Polk", "text:Denon PMA-600NE → Polk"), 1.15, "top"], ["must", .7, T("Loud enough: about 96–102 dB peaks at 3 m", "Suena de sobra: picos de unos 96–102 dB a 3 m")], ["ring", 1.0, T("text:Fits Loud enough", "text:Encaja Suena de sobra")], ["unring", 2]]},
  {"k": "tool", "head": T("Now *4 metres*,\ncinema loud", "Ahora a *4 metros*,\nvolumen de cine"),
   "say": [T("Now I sit four metres away, and play it as loud as a cinema.", "Ahora me siento a cuatro metros, y lo pongo tan alto como en el cine."), T("Here it may run out of power.", "Aquí puede quedarse corto.")],
   "do": [["open", None, T("#ga details[data-d=all], #ga details.more", "#ga details[data-d=all], #ga details.more")], ["tap", .3, B("dist", 4)], ["tap", .75, B("loud", "high")], ["see", 1.0, T("text:Denon PMA-600NE → Polk", "text:Denon PMA-600NE → Polk"), 1.15, "top"], ["must", 1.1, T("May run out of power for loud scenes: about 93–101 dB peaks at 4 m", "93–101 dB a 4 m")], ["ring", 1.3, T("text:Fits, with a condition May run", "text:Encaja, con una condición Puede")], ["unring", 2]], "tail": .5},
  {"k": "draw", "head": T("Same 45 watts", "Los mismos 45 vatios"), "meter": {"need": 95, "needl": T("lively room: 95 dB", "salón animado: 95 dB"), "needAt": .3, "lo": 82, "hi": 108,
    "rows": [{"l": T("3 metres", "3 metros"), "a": 96, "b": 102, "v": "96–102 dB", "at": 0}, {"l": T("4 metres", "4 metros"), "a": 93, "b": 101, "v": "93–101 dB", "c": "#ff7a1a", "at": .35}]},
   "say": [T("Distance costs you more than watts. Doubling the watts adds only three decibels.", "La distancia te cuesta más que los vatios. Duplicar los vatios solo suma tres decibelios.")]},
  {"k": "draw", "head": T("In our catalogue", "En nuestro catálogo"), "vs": [{"l": T("Speakers these 45 watts play loud enough, at 3 m", "Altavoces que estos 45 vatios mueven de sobra, a 3 m"), "v": T("390 of 426", "390 de 426"), "s": T("The other 36: near the limit", "Los otros 36: al límite"), "c": "#14766b"}],
   "say": [T("At three metres, it is enough for three hundred and ninety of the four hundred and twenty-six speakers in our catalogue.", "A tres metros, basta para trescientos noventa de los cuatrocientos veintiséis altavoces del catálogo.")]},
  end("Can *your* amp\ndrive them?", "¿Puede *tu*\nampli con ellos?", "Check your own pair, at", "Comprueba tu pareja, en")],
 "post": T("45 watts sounds tiny. At 3 metres it was enough for 390 of the 426 speakers in our catalogue. How many watts do you have? #hifi #amplifier #speakers #stereo", "45 vatios parecen pocos. A 3 metros bastan para 390 de los 426 altavoces del catálogo. ¿Cuántos tienes tú? #hifi #amplificador #altavoces #estereo"),
 "page": PAGE["can-my-amp-drive-my-speakers"]}

S["boomy"] = {
 "title": T("Why your subwoofer sounds bad", "Por qué tu subwoofer suena mal"),
 "q": "r=fix",
 "scenes": [
  {"k": "hook", "big": T("Your sub isn't bad.\nIt's in a *bad spot*.", "Tu sub no es malo.\nEstá *mal puesto*."), "fs": 100, "y": 170, "room": {"sofa": WALL, "items": [*FRONT, {"k": "sub", "x": 120, "y": 140}], "zone": [{"x": 110, "y": 130, "r": 230}]},
   "say": [T("Your subwoofer probably isn't bad. It's in a bad spot.", "Tu subwoofer seguramente no es malo. Está mal puesto.")]},
  {"k": "tool", "head": T("Problem: *boomy bass*", "Problema: *retumba*"),
   "say": [T("I pick, bass booms.", "Elijo, los graves retumban."), T("Step one is free. Turn the sub down three decibels, and play the same song.", "El primer paso es gratis. Baja el sub tres decibelios, y pon la misma canción.")],
   "do": [["cut", None, "#ga [data-q=what]", 1, "top"], ["tap", .5, B("what", "bass")], ["see", 1.0, T("text:Step 1", "text:Paso 1"), 1.12, "top"], ["must", 1.05, T("Lower the subwoofer by 3 dB", "Baja el subwoofer 3 dB")]]},
  {"k": "tool", "head": T("Didn't help?\nIt *moves on*.", "¿No ayuda?\nPasa *al siguiente*."),
   "say": [T("No change? It gives you the next test.", "¿Sigue igual? Te da la siguiente prueba."), T("Lean forty centimetres forward. If the boom drops, your seat is the problem.", "Inclínate cuarenta centímetros hacia delante. Si retumba menos, el problema es tu asiento.")],
   "do": [["tap", .2, "#ga .opt .same"], ["tap", .85, "#ga .opt .same"], ["see", 1.05, T("text:Step 3", "text:Paso 3"), 1.12, "top"], ["must", 1.1, T("Move your head forward", "Adelanta la cabeza")]]},
  {"k": "draw", "head": T("Then: *out of the corner*", "Luego: *fuera de la esquina*"), "room": {"sofa": WALL, "items": [*FRONT, {"k": "sub", "x": 120, "y": 140, "to": [{"x": 120, "y": 400, "at": .35}]}], "zone": [{"x": 110, "y": 130, "r": 230, "off": .4}]},
   "say": [T("And slide the sub half a metre out of the corner. Corners make some notes much louder.", "Y saca el sub medio metro de la esquina. Las esquinas refuerzan mucho algunas notas.")]},
  end("Six tests.\n*Zero* dollars.", "Seis pruebas.\n*Cero* euros.", "All six are free, at", "Las seis son gratis, en")],
 "post": T("Don't sell the sub yet. Try these three tests first. Which one worked? #subwoofer #bass #hometheater #hifi", "No vendas el sub todavía. Prueba antes estas tres cosas. ¿Cuál te funcionó? #subwoofer #graves #cineencasa #hifi"),
 "page": PAGE["why-does-my-bass-sound-boomy"]}

_RIG = "r=upgrade&rk=cinema&rg=avr_1_denon-avr-x1800h_~front_2_polk-audio-monitor-xt20_~center_1_polk-audio-monitor-xt30_~sub_1_svs-pb-1000-pro_&ak=sub2&co="
S["twosubs"] = {
 "title": T("Do you really need two subwoofers?", "¿De verdad necesitas dos subwoofers?"),
 "q": T(_RIG + "US", _RIG + "ES"),
 "scenes": [
  {"k": "hook", "big": T("A second *subwoofer*?\nWhat for?", "¿Un segundo *subwoofer*?\n¿Para qué?"), "fs": 92, "y": 180, "room": {"sofa": FREE, "items": [*FRONT, {"k": "sub", "x": 130, "y": 150}, {"k": "sub", "x": 770, "y": 720, "at": .45}]},
   "say": [T("Thinking about a second subwoofer? What for?", "¿Piensas en un segundo subwoofer? ¿Para qué?")]},
  {"k": "tool", "head": T("Want it *deeper*?", "¿Más *profundos*?"),
   "say": [T("What do you want from it? Deeper notes.", "¿Qué buscas? Notas más profundas."), T("Then no. Two identical subs play louder, not deeper.", "Entonces, no. Dos subs iguales suenan más fuerte, no más profundo."), T("Cost of the upgrade: zero.", "Coste de la mejora: cero.")],
   "do": [["cut", None, ANS, 1, "top"], ["tap", .75, B("wish", "deep")], ["see", 1.0, ANS, 1, "top"], ["must", 1.1, T("Your subwoofer already reaches the lowest notes people hear", "tu subwoofer ya llega a las notas")], ["see", 1.95, CASH, 1.2], ["ring", 2.3, T("text:$0", "text:0 €")], ["unring", 3]]},
  {"k": "tool", "head": T("The same in *every seat*?", "¿Igual en *cada asiento*?"),
   "say": [T("Now I want the same bass in every seat.", "Ahora quiero los mismos graves en todos los asientos."), T("That can work. If the two subs stand in different places.", "Eso puede funcionar. Si los dos subs van en sitios distintos.")],
   "do": [["tap", .1, '#ga [data-q=ask] button[data-v="sub2"]'], ["tap", .85, B("wish", "even")], ["see", 1.05, ANS, 1, "top"], ["must", 1.15, T("A second sub can even out the bass between seats, if both can stand in different places.", "Un segundo sub puede igualar los graves entre asientos, si los dos caben en sitios distintos.")], ["ring", 1.4, "#ga .adv3 .tot >> 0"]], "tail": .4},
  end("Ask *before*\nyou buy.", "Pregunta *antes*\nde comprar.", "Ask about your own system, at", "Pregunta por tu sistema, en")],
 "post": T("For deeper bass: no. For the same bass in every seat: maybe. Do you run one sub or two? #subwoofer #hometheater #bass #homecinema", "Para graves más profundos: no. Para igualar los asientos: quizá. ¿Tú tienes uno o dos? #subwoofer #cineencasa #graves #homecinema"),
 "page": PAGE["upgrade"]}

S["small51"] = {
 "title": T("5.1 in a small living room", "5.1 en un salón pequeño"),
 "q": T("r=build&co=GB&c=GBP&g=movies&b=2000&so=wall&si=both&sz=s", "r=build&co=ES&g=movies&b=2000&so=wall&si=both&sz=s"),
 "scenes": [
  {"k": "hook", "big": T("*5.1* in a small room?\nSofa on the wall?", "¿*5.1* en un salón pequeño?\n¿Con el sofá en la pared?"), "fs": 84, "y": 190, "room": {"sofa": WALL, "items": [*FRONT, CEN]},
   "say": [T("Small living room, sofa against the wall. Can you still have {five point one|5.1}?", "Salón pequeño, sofá contra la pared. ¿Cabe un {cinco punto uno|5.1}?")]},
  {"k": "draw", "head": T("Yes: *beside* you,\nnot behind", "Sí: a los *lados*,\nno detrás"), "room": {"sofa": WALL, "items": [*FRONT, CEN, {"l": "SL", "x": 110, "y": 650, "at": .25}, {"l": "SR", "x": 790, "y": 650, "at": .35}, {"k": "sub", "x": 120, "y": 330, "at": .7}]},
   "say": [T("Yes. The two surrounds go at your sides, slightly forward, and a little above your ears.", "Sí. Los dos envolventes van a tus lados, algo adelantados, y un poco por encima del oído.")]},
  {"k": "tool", "head": T("Space on *both sides*", "Sitio a *los dos lados*"),
   "say": [T("With space on both sides, the tool builds {five point one|5.1}.", "Con sitio a los dos lados, la herramienta monta un {cinco punto uno|5.1}.")],
   "do": [["cut", None, "#ga .sys", 1.1, "top"], ["must", .1, "5.1", T("Total: £1,475", "≈ 1638 €")], ["ring", .55, "#ga .sys p >> 0"], ["unring", 1]]},
  {"k": "tool", "head": T("Only *one* side?", "¿Solo *un* lado?"),
   "say": [T("But if one side is open, I press one side only.", "Pero si un lado está abierto, pulso, solo a un lado."), T("It drops to {three point one|3.1}, and saves you the money.", "Baja a {tres punto uno|3.1}, y te ahorra ese dinero.")],
   "do": [["open", None, "#ga details[data-d=all]"], ["open", None, "#ga details[data-d=room]"], ["tap", .75, B("sides", "one")], ["see", 1.0, "#ga .sys", 1.1, "top"], ["must", 1.05, "3.1", T("Total: £1,296", "≈ 1423 €")], ["ring", 1.35, "#ga .sys p >> 0"]]},
  {"k": "draw", "head": T("One wall missing", "Falta una pared"), "room": {"open": 1, "sofa": WALL, "items": [*FRONT, CEN, {"k": "sub", "x": 120, "y": 330}, {"l": "SL", "x": 110, "y": 650}, {"k": "x", "x": 790, "y": 650, "at": .3}]},
   "say": [T("A good {three point one|3.1} beats a badly placed {five point one|5.1}.", "Un buen {tres punto uno|3.1} vale más que un {cinco punto uno|5.1} mal colocado.")]},
  end("What fits\n*your* room?", "¿Qué cabe en\n*tu* salón?", "Try your room, at", "Prueba con tu salón, en")],
 "post": T("Sofa on the wall does not rule out 5.1. A missing side wall might. Show me your room. #surroundsound #hometheater #livingroom #homecinema", "El sofá en la pared no impide un 5.1. Que falte una pared lateral, quizá sí. ¿Cómo es tu salón? #cineencasa #sonidoenvolvente #salon #homecinema"),
 "page": PAGE["5-1-with-sofa-against-the-wall"]}

S["ampfirst"] = {
 "title": T("What do you buy first: amp or speakers?", "¿Qué compras primero: amplificador o altavoces?"),
 "q": T("r=build&co=US&g=music&b=300", "r=build&co=ES&g=music&b=300"),
 "scenes": [
  {"k": "hook", "big": T("Buy first:\n*amp* or\n*speakers*?", "¿Primero\n*ampli* o\n*altavoces*?"), "fs": 160, "art": "wave", "say": [T("First hi-fi. Do you buy the amp first, or the speakers?", "Tu primer equipo. ¿Compras antes el amplificador, o los altavoces?")]},
  {"k": "tool", "head": T("*$300*, for music", "*300 €*, para música"),
   "say": [T("With three hundred, for music, the answer is neither.", "Con trescientos euros, para música, la respuesta es ninguno."), T("Speakers with the amplifier already inside.", "Altavoces con el amplificador ya dentro.")],
   "do": [["cut", None, "#ga [data-q=budget]", 1], ["see", .4, "#ga .sys", 1, "top"], ["must", .5, T("Speakers with the amplifier inside", "Altavoces con amplificador dentro"), T("Total: $249", "Total: ≈ 202 € (estimado)")], ["ring", 1.0, "#ga .sys p >> 0"], ["unring", 2]]},
  {"k": "tool", "head": T("Now *$1,000*", "Ahora, *1000 €*"),
   "say": [T("Now a thousand. It splits: a separate amp, and a pair of speakers.", "Ahora mil. Se separa: un amplificador, y una pareja de altavoces."), T("So you can change one, and keep the other.", "Así cambias uno, y conservas el otro.")],
   "do": [["type", .1, "#ga [data-q=budget] input", "1000"], ["see", .55, "#ga .sys", 1, "top"], ["must", .65, T("Amplifier and a pair of speakers", "Amplificador y pareja de altavoces"), T("≈ $623", "≈ 584 €")]]},
  {"k": "draw", "head": T("So, what first?", "Entonces, ¿qué va antes?"), "note": NOTE2, "vs": [{"l": T("Under $300", "Hasta 300 €"), "v": T("$249", "≈ 202 €"), "s": T("Speakers with the amp inside", "Altavoces con ampli dentro")}, {"l": T("Around $1,000", "Con 1000 €"), "v": T("≈ $623", "≈ 584 €"), "s": T("Amp + pair of speakers", "Ampli + pareja de altavoces"), "at": .5}],
   "say": [T("Small budget, one purchase. Bigger budget, two boxes you can upgrade one by one.", "Con poco, una sola compra. Con más, dos piezas que mejoras de una en una.")]},
  end("What would you\nget for *yours*?", "¿Y con *tu*\npresupuesto?", "Type your number, at", "Escribe tu cifra, en")],
 "post": T("Amp first or speakers first? Under $300 the tool said: neither. What did you buy first? #hifi #stereo #speakers #vinyl", "¿Antes el ampli o los altavoces? Con 300 € la herramienta dijo: ninguno. ¿Tú por dónde empezaste? #hifi #estereo #altavoces #vinilo"),
 "page": PAGE["build-a-system"]}

S["free"] = {
 "title": T("Better sound tonight, for $0", "Mejor sonido esta noche, por 0 €"),
 "q": "r=upgrade&rk=stereo&rg=amp_1__~front_2__",
 "scenes": [
  {"k": "hook", "big": T("Better sound\ntonight.\n*Cost: $0*", "Mejor sonido\nesta noche.\n*Coste: 0 €*"), "fs": 138, "emoji": "🛋️", "ey": 860, "es": 320, "say": [T("Better sound tonight, without buying anything.", "Mejor sonido esta noche, sin comprar nada.")]},
  {"k": "tool", "head": T("I ask what is *free*", "Pregunto qué es *gratis*"),
   "say": [T("Amp and two speakers. I ask, what can I improve for free?", "Ampli y dos altavoces. Pregunto, ¿qué puedo mejorar gratis?"), T("It says: buy nothing. Move things.", "Me dice: no compres nada. Mueve cosas.")],
   "do": [["cut", None, "#ga [data-q=rk]", 1, "top"], ["tap", .75, B("ask", "free")], ["tap", 1.0, GO], ["see", 1.45, ANS, 1, "top"], ["must", 1.6, T("These steps cost nothing.", "Estos pasos no cuestan nada.")]]},
  {"k": "draw", "head": T("1. Make a *triangle*", "1. Haz un *triángulo*"), "room": {"sofa": {"x": 560, "y": 740, "to": [{"x": 450, "y": 600, "at": .3}]}, "items": [{"l": "L", "x": 330, "y": 150, "to": [{"x": 200, "y": 170, "at": .3}]}, {"l": "R", "x": 600, "y": 150, "to": [{"x": 700, "y": 170, "at": .3}]}]},
   "say": [T("One. As far between the speakers as from each speaker to you.", "Uno. La misma distancia entre altavoces que de cada uno a ti.")]},
  {"k": "draw", "head": T("2. Off the *wall*", "2. Lejos de la *pared*"), "room": {"sofa": FREE, "items": [{"l": "L", "x": 200, "y": 112, "to": [{"x": 200, "y": 230, "at": .3}]}, {"l": "R", "x": 700, "y": 112, "to": [{"x": 700, "y": 230, "at": .3}]}], "zone": [{"x": 200, "y": 90, "r": 120, "off": .4}, {"x": 700, "y": 90, "r": 120, "off": .4}]},
   "say": [T("Two. Pull them twenty to thirty centimetres off the wall, step by step.", "Dos. Sepáralos veinte o treinta centímetros de la pared, paso a paso.")]},
  {"k": "draw", "head": T("3. *Same song*,\nsame volume", "3. *Misma canción*,\nmismo volumen"), "list": [{"l": T("Move *one* thing", "Mueve *una* cosa")}, {"l": T("Play the same song", "Pon la misma canción")}, {"l": T("Better? Keep it", "¿Mejor? Déjalo así")}],
   "say": [T("Three. Change one thing at a time.", "Tres. Cambia una sola cosa cada vez."), T("Play the same song, at the same volume.", "Pon la misma canción, al mismo volumen."), T("Better? Keep it. Worse? Undo it.", "¿Mejor? Déjalo. ¿Peor? Deshazlo.")]},
  end("Get *your* list", "Saca *tu* lista", "Your own free list is at", "Tu lista gratis está en")],
 "post": T("Move the speakers before you replace them. What changed the most in your room? #hifi #stereo #speakers #audiotips", "Mueve los altavoces antes de cambiarlos. ¿Qué cambió más en tu sala? #hifi #estereo #altavoces #audio"),
 "page": PAGE["upgrade"]}

S["dialogue"] = {
 "title": T("Can't hear the dialogue? Two settings to try", "¿No entiendes los diálogos? Prueba dos ajustes"),
 "q": "r=fix",
 "scenes": [
  {"k": "hook", "big": T("“What did\nhe *say*?”", "«¿Qué ha\n*dicho*?»"), "fs": 176, "emoji": "📺", "ey": 820, "es": 340, "say": [T("What did he say? Again?", "¿Qué ha dicho? ¿Otra vez?")]},
  {"k": "tool", "head": T("Don't buy.\n*Test*.", "No compres.\n*Prueba*."),
   "say": [T("Before you buy a soundbar, pick, I can't make out speech.", "Antes de comprar una barra, elige, no entiendo los diálogos."), T("First, turn on the speech mode of your TV, and play the scene again.", "Primero, activa el modo de voz de la tele, y repite la escena.")],
   "do": [["cut", None, "#ga [data-q=what]", 1, "top"], ["tap", .75, B("what", "speech")], ["see", 1.0, T("text:Step 1", "text:Paso 1"), 1.12, "top"], ["must", 1.05, T("Turn on the speech mode", "Activa el modo de voz")]]},
  {"k": "tool", "head": T("Still nothing?\nTry *PCM*", "¿Sigue igual?\nPrueba *PCM*"),
   "say": [T("No change? Next one.", "¿Igual? La siguiente."), T("Set the TV's sound output from auto to {P C M|PCM}. That is plain stereo.", "Cambia la salida de sonido de la tele, de automático a {pe ce eme|PCM}. Es estéreo normal.")],
   "do": [["tap", .4, "#ga .opt .same"], ["see", .95, T("text:Step 2", "text:Paso 2"), 1.12, "top"], ["must", 1.05, "PCM"]]},
  {"k": "tool", "head": T("Better? *Keep it*.", "¿Mejor? *Quédatelo*."),
   "say": [T("Better? It tells you to keep that change, and stop there.", "¿Mejor? Te dice que lo dejes así, y pares ahí.")],
   "do": [["tap", .15, "#ga .opt .better"], ["see", .45, T("text:Keep this change", "text:Quédate con este cambio"), 1.12], ["must", .55, T("Keep this change: send plain stereo", "Quédate con este cambio")]], "tail": .4},
  end("Six steps,\nall *undoable*", "Seis pasos,\ntodos *reversibles*", "All the steps are at", "Todos los pasos están en")],
 "post": T("Two TV settings to try before you buy anything. Did PCM help? #tv #soundbar #hometheater #tvtips", "Dos ajustes de la tele antes de comprar nada. ¿Te ayudó PCM? #tele #barradesonido #cineencasa #trucos"),
 "page": PAGE["cant-hear-dialogue-on-tv"]}

S["volts"] = {
 "title": T("Don't plug a US receiver in in Europe", "No enchufes un receptor de EE. UU. en España"),
 "q": T("r=check&s=tv&bx=denon-avr-s570bt&sp=mission-lx-4-mkii&m=3&co=GB", "r=check&s=tv&bx=denon-avr-s570bt&sp=mission-lx-4-mkii&m=3&co=ES"),
 "scenes": [
  {"k": "hook", "bad": 1, "big": T("Cheap receiver\nfrom the *US*?\n*Stop.*", "¿Receptor barato\nde *EE. UU.*?\n*Para.*"), "fs": 128, "emoji": "🔌", "ey": 860, "es": 330, "say": [T("Found a cheap receiver from the US? Don't plug it in yet.", "¿Has visto un receptor barato de Estados Unidos? No lo enchufes todavía.")]},
  {"k": "tool", "bad": 1, "head": T("Everything fits…", "Todo encaja…"),
   "say": [T("The sockets fit. The power is fine.", "Las tomas encajan. La potencia es correcta.")],
   "do": [["cut", None, "text:Denon AVR-S570BT → Mission", 1.1, "top"], ["must", .1, T("Loud enough: about 101–106 dB", "Suena de sobra: picos de unos 101–106 dB")]]},
  {"k": "tool", "bad": 1, "head": T("…except the *voltage*", "…menos el *voltaje*"),
   "say": [T("But this version is made for a hundred and twenty volts, and the UK uses two hundred and thirty.", "Pero esta versión es de ciento veinte voltios, y en España hay doscientos treinta."), T("The answer is red. Do not plug it in.", "La respuesta es roja. No la enchufes.")],
   "do": [["see", None, T("text:Mains voltage", "text:Voltaje"), 1.1, "top"], ["must", .2, T("Wrong voltage: this version is made for 120 V and your country uses 230 V. Do not plug it in.", "Voltaje equivocado: esta versión es de 120 V y tu país usa 230 V. No la enchufes.")], ["ring", 1.0, T("text:Does not fit Denon", "text:No encaja Denon")], ["unring", 2]]},
  {"k": "draw", "head": T("Read the *back label*", "Lee la *etiqueta trasera*"), "list": [{"l": "120 V  60 Hz", "m": "no"}, {"l": "230 V  50 Hz", "m": "ok"}, {"l": T("100–240 V: anywhere", "100–240 V: en todas partes"), "m": "ok"}],
   "say": [T("Look at the label. A hundred and twenty only: no.", "Mira la etiqueta. Solo ciento veinte: no."), T("Two hundred and thirty: yes.", "Doscientos treinta: sí."), T("A hundred to two hundred and forty works anywhere. A plug adapter changes nothing.", "De cien a doscientos cuarenta sirve en cualquier sitio. Un adaptador de enchufe no cambia nada.")]},
  end("Check *before*\nyou import", "Comprueba *antes*\nde importar", "Check your model and country, at", "Comprueba tu modelo y tu país, en")],
 "post": T("The adapter fits. The voltage doesn't. Check the label on the back first. #avreceiver #hometheater #hifi #electronics", "El adaptador encaja. El voltaje, no. Mira antes la etiqueta trasera. #receptorav #cineencasa #hifi #electronica"),
 "page": PAGE["can-i-use-120v-amplifier-in-europe"]}

S["neighbours"] = {
 "title": T("Home cinema with neighbours: one button", "Cine en casa con vecinos: un botón"),
 "q": T("r=build&co=GB&c=GBP&g=movies&b=2000", "r=build&co=ES&g=movies&b=2000"),
 "scenes": [
  {"k": "hook", "big": T("Neighbours\nbehind the wall?\nPress *this*.", "¿Vecinos al\notro lado?\nPulsa *esto*."), "fs": 132, "emoji": "🤫", "ey": 850, "es": 330, "say": [T("Home cinema, and neighbours behind the wall?", "¿Cine en casa, y vecinos al otro lado de la pared?")]},
  {"k": "tool", "head": T("The full system", "El sistema completo"),
   "say": [T("This is the system it picked. With a subwoofer.", "Este es el sistema que eligió. Con subwoofer.")],
   "do": [["cut", None, "#ga .sys", 1, "top"], ["see", .35, TOT, 1.05], ["must", .4, T("Total: £1,296", "Total: ≈ 1423 € (estimado)")]]},
  {"k": "tool", "head": T("*Neighbour-friendly*", "*Apto para vecinos*"),
   "say": [T("I press, neighbour-friendly. The subwoofer goes.", "Pulso, apto para vecinos. El subwoofer desaparece."), T("It tells you what you lose, and how much you save.", "Y te dice qué pierdes, y cuánto te ahorras.")],
   "do": [["tap", .2, "#ga .acts [data-a=quiet]"], ["see", .5, "#ga .last", 1, "top"], ["must", .7, T("Deep bass goes through walls, so this version has no subwoofer.", "Pierdes el subwoofer"), T("−£220", "−263 €")], ["see", 1.25, T("text:Price difference", "text:Diferencia de precio"), 1.2], ["ring", 1.4, T("text:Price difference ^", "text:Diferencia de precio ^")], ["unring", 2]], "tail": .4},
  {"k": "draw", "head": T("Why the *sub* goes", "Por qué se va el *sub*"), "room": {"sofa": FREE, "items": [*FRONT, CEN, {"k": "sub", "x": 130, "y": 330}, {"k": "x", "x": 130, "y": 330, "at": .55}], "zone": [{"x": 40, "y": 330, "r": 210, "off": .7}]},
   "say": [T("Deep bass goes straight through walls. Voices and effects, much less.", "Los graves profundos atraviesan las paredes. Las voces y los efectos, mucho menos.")]},
  end("Change it\nwith *one press*", "Cámbialo con\n*un toque*", "Build yours, at", "Monta el tuyo, en")],
 "post": T("One press and the subwoofer is gone. Could you live without it? #hometheater #apartmentliving #subwoofer #neighbors", "Un toque y adiós al subwoofer. ¿Podrías vivir sin él? #cineencasa #vecinos #subwoofer #piso"),
 "page": PAGE["build-a-system"]}

S["filmsmusic"] = {
 "title": T("Same $1,000: films or music?", "Los mismos 1000 €: ¿cine o música?"),
 "q": T("r=build&co=US&g=movies&b=1000", "r=build&co=ES&g=movies&b=1000"),
 "scenes": [
  {"k": "hook", "big": T("Same *$1,000*.\nFilms 🎬 or\nmusic 🎤?", "Los mismos\n*1000 €*. ¿Cine 🎬\no música 🎤?"), "fs": 136, "art": "wave", "say": [T("Same thousand dollars. Films, or music?", "Los mismos mil euros. ¿Cine, o música?")]},
  {"k": "tool", "head": T("*Films*: three speakers", "*Cine*: tres altavoces"),
   "say": [T("For films, you get a receiver, and a centre speaker just for voices.", "Para cine, un receptor, y un altavoz central solo para las voces.")],
   "do": [["cut", None, "#ga .sys", 1, "top"], ["must", .1, T("Total: $907", "Total: ≈ 898 € (estimado)")], ["see", .5, TOT, 1.0]]},
  {"k": "tool", "head": T("One tap: *music*", "Un toque: *música*"),
   "say": [T("I change one answer, to music.", "Cambio una respuesta, a música."), T("The receiver goes. The centre goes. Now it is one amp, and two speakers.", "Fuera el receptor. Fuera el central. Queda un ampli, y dos altavoces.")],
   "do": [["tap", .55, B("goal", "music")], ["see", 1.0, "#ga .sys", 1, "top"], ["must", 1.1, T("Total: ≈ $623 (estimate)", "Total: ≈ 584 € (estimado)")], ["see", 1.5, TOT, 1.0]]},
  {"k": "draw", "head": T("One answer changed", "Una respuesta distinta"), "note": NOTE2, "vs": [{"l": T("🎬 Films", "🎬 Cine"), "v": T("$907", "≈ 898 €"), "s": T("Receiver + 3 speakers", "Receptor + 3 altavoces")}, {"l": T("🎤 Music", "🎤 Música"), "v": T("≈ $623", "≈ 584 €"), "s": T("Amp + 2 speakers", "Ampli + 2 altavoces"), "at": .4}],
   "say": [T("Stereo music has nothing for a centre speaker to do, so you don't pay for one.", "La música en estéreo no usa el altavoz central, así que no lo pagas.")]},
  end("Films or music?\n*You* choose.", "¿Cine o música?\n*Tú* eliges.", "Change the answer yourself, at", "Cambia tú la respuesta, en")],
 "post": T("Change one answer and the whole system changes. Are you films or music? #hifi #hometheater #stereo #speakers", "Cambias una respuesta y cambia todo el equipo. ¿Eres de cine o de música? #hifi #cineencasa #estereo #altavoces"),
 "page": PAGE["build-a-system"]}

S["cheaper"] = {
 "title": T("“Make it cheaper”: what do you lose?", "«Hazlo más barato»: ¿qué pierdes?"),
 "q": T("r=build&co=US&g=movies&b=1000", "r=build&co=ES&g=movies&b=1000"),
 "scenes": [
  {"k": "hook", "big": T("“Make it\n*cheaper*.”\nThen what?", "«Hazlo más\n*barato*.»\n¿Y qué pierdes?"), "fs": 140, "emoji": "💸", "ey": 860, "es": 330, "say": [T("Make it cheaper. Fine. But what do you lose?", "Hazlo más barato. Vale. Pero, ¿qué pierdes?")]},
  {"k": "tool", "head": T("The starting point", "El punto de partida"),
   "say": [T("A receiver and three speakers, around nine hundred.", "Un receptor y tres altavoces, unos novecientos.")],
   "do": [["cut", None, "#ga .sys", 1, "top"], ["see", .4, TOT, 1.05], ["must", .5, T("Total: $907", "Total: ≈ 898 € (estimado)")]]},
  {"k": "tool", "head": T("It *stops* and warns you", "*Para* y te avisa"),
   "say": [T("I press, make it cheaper.", "Pulso, hazlo más barato."), T("It changes nothing yet. First it shows what you give up.", "Aún no cambia nada. Antes te enseña a qué renuncias."), T("Your home cinema becomes a soundbar.", "Tu cine en casa pasa a ser una barra de sonido.")],
   "do": [["tap", .6, "#ga .acts [data-a=cheaper]"], ["see", 1.0, "#ga .trade", 1.05, "top"], ["must", 1.1, T("We changed nothing yet.", "Aún no hemos cambiado nada."), T("−$747", "−468 €")], ["ring", 2.0, T("text:Your home cinema becomes", "text:Tu cine en casa pasa")], ["unring", 3]]},
  {"k": "tool", "head": T("*You* decide", "*Tú* decides"),
   "say": [T("Then you choose. Accept, or keep your system.", "Y eliges tú. Aceptar, o quedarte con lo tuyo.")],
   "do": [["see", None, "#ga .trade button >> 0", 1.1], ["ring", .4, "#ga .trade button >> 0"], ["unring", .68], ["ring", .7, "#ga .trade button >> 1"], ["unring", 1]]},
  end("Cheaper,\nwith *no tricks*", "Más barato,\n*sin trampas*", "Try it on your own budget, at", "Pruébalo con tu presupuesto, en")],
 "post": T("Cheaper always costs something. This time it says what. Accept or keep? #hometheater #soundbar #budget #homecinema", "Más barato siempre cuesta algo. Aquí te dice qué. ¿Aceptar o quedártelo? #cineencasa #barradesonido #presupuesto #homecinema"),
 "page": PAGE["build-a-system"]}

S["receivers"] = {
 "title": T("$449 or $849 receiver: will you hear it?", "Receptor de 469 € o de 699 €: ¿lo oirás?"),
 "q": T("r=compare&ma=denon-avr-s570bt&mb=denon-avr-x1800h&co=US", "r=compare&ma=denon-avc-s670h&mb=denon-avr-x1800h&co=ES&c=EUR"),
 "scenes": [
  {"k": "hook", "big": T("*$449* or *$849*.\nWill you\nhear it?", "¿*469 €* o *699 €*?\n¿Se oye la\ndiferencia?"), "fs": 118, "art": "wave", "say": [T("Two receivers. Four hundred dollars apart. Will you hear the difference?", "Dos receptores. Doscientos treinta euros de diferencia. ¿La vas a oír?")]},
  {"k": "tool", "head": T("*Power*: no", "*Potencia*: no"),
   "say": [T("I compare them. Seventy watts against eighty.", "Los comparo. Setenta y cinco vatios contra ochenta."), T("The power difference is too small to hear.", "La diferencia de potencia es demasiado pequeña para oírla.")],
   "do": [["cut", None, "#ga [data-q=a]", 1, "top"], ["see", .55, T("text:What it means at home", "text:Qué significa en casa"), 1.1, "top"], ["must", .7, T("The power difference is too small to hear.", "La diferencia de potencia es demasiado pequeña para oírla.")], ["ring", 1.0, T("text:Note The power difference", "text:Nota La diferencia de potencia")], ["unring", 2]]},
  {"k": "tool", "head": T("So what do you *pay* for?", "¿Y qué *pagas* entonces?"),
   "say": [T("You pay for seven channels instead of five. And Audyssey room calibration.", "Pagas siete canales en vez de cinco. Y una calibración de sala más completa.")],
   "do": [["see", None, "#ga table", 1.0, "top"], ["must", .2, "Audyssey MultEQ XT"], ["ring", .3, "#ga table tr >> 1"], ["unring", .55], ["see", .5, T("text:Room calibration", "text:Calibración de sala"), 1.0], ["swipe", .55, "#ga .scr", 60], ["ring", .75, T("#ga table tr >> 4", "#ga table tr >> 3")]]},
  {"k": "draw", "head": T("Worth it *only if*…", "Compensa *solo si*…"), "note": T("Denon’s own spec pages, read 29 Dec 2026", "Fichas de Denon, leídas el 29 dic 2026"), "list": [{"l": T("you have room for *7* speakers", "te caben *7* altavoces"), "m": "ok"}, {"l": T("you want *Atmos* or built-in *Wi-Fi*", "quieres *Dolby Atmos*"), "m": "ok"}, {"l": T("you want “more watts”", "buscas «más vatios»"), "m": "no"}],
   "say": [T("Worth it if you have room for seven speakers,", "Compensa si te caben siete altavoces,"), T("or want Atmos, or Wi-Fi streaming.", "o si quieres Dolby Atmos."), T("Not for more watts.", "No por los vatios.")]},
  end("Compare *before*\nyou pay more", "Compara *antes*\nde pagar más", "Compare your two models, at", "Compara tus dos modelos, en")],
 "post": T("70 W vs 80 W: you won't hear it. What you pay for: 7 channels, Atmos, Wi-Fi. #avreceiver #hometheater #denon #hifi", "75 W contra 80 W: no lo oirás. Lo que pagas: 7 canales y Atmos. #receptorav #cineencasa #denon #hifi"),
 "page": PAGE["compare"]}

S["turntable"] = {
 "title": T("New turntable, almost no sound?", "¿Tocadiscos nuevo y casi no suena?"),
 "q": T("r=check&s=tt&bx=wiim-amp&sp=polk-audio-monitor-xt20&m=3&co=GB", "r=check&s=tt&bx=wiim-amp&sp=polk-audio-monitor-xt20&m=3&co=ES"),
 "scenes": [
  {"k": "hook", "big": T("New turntable.\nAlmost\n*no sound*?", "Tocadiscos nuevo.\n¿Casi *no suena*?"), "fs": 122, "art": "vinyl", "say": [T("New turntable, and almost no sound?", "¿Tocadiscos nuevo, y casi no suena?")]},
  {"k": "tool", "head": T("*One box* is missing", "Falta *una caja*"),
   "say": [T("I check a turntable with a modern streaming amp.", "Compruebo un tocadiscos con un ampli moderno."), T("It finds the missing part. A phono preamp.", "Encuentra lo que falta. Un previo de phono.")],
   "do": [["cut", None, T("text:This works once", "text:Funciona cuando"), 1, "top"], ["must", .1, T("Phono preamp", "Previo de phono")], ["see", 1.4, T("text:Needs one more thing There is no phono", "text:Falta una cosa más Aquí no hay"), 1.15], ["ring", 1.55, T("text:Needs one more thing There is no phono", "text:Falta una cosa más Aquí no hay")]]},
  {"k": "draw", "head": T("The full chain", "La cadena completa"), "chain": {"top": 470, "nodes": [{"l": T("Turntable", "Tocadiscos")}, {"l": T("Phono preamp", "Previo de phono"), "via": "RCA", "hot": 1, "at": .3}, {"l": T("Amplifier", "Amplificador"), "via": "RCA", "at": .55}, {"l": T("Speakers", "Altavoces"), "via": T("speaker wire", "cable de altavoz"), "at": .7}]},
   "say": [T("Turntable, phono preamp, amplifier, speakers.", "Tocadiscos, previo de phono, amplificador, altavoces.")]},
  {"k": "draw", "head": T("You may *already* have it", "Quizá *ya* lo tienes"), "list": [{"l": T("PHONO / LINE switch on the turntable", "Interruptor PHONO / LINE en el tocadiscos"), "m": "ok"}, {"l": T("PHONO input on the amp", "Entrada PHONO en el ampli"), "m": "ok"}, {"l": T("Neither? You need the box", "¿Ninguno? Te falta la caja"), "m": "n"}],
   "say": [T("Look for a phono-line switch on the turntable.", "Busca un interruptor phono-line en el tocadiscos."), T("Or a phono input on the amp.", "O una entrada phono en el ampli."), T("Neither? Then you need that box.", "¿Ninguno? Entonces te falta esa caja.")]},
  end("Check *your*\nchain", "Comprueba\n*tu* cadena", "Check your turntable, at", "Comprueba tu tocadiscos, en")],
 "post": T("Quiet, thin sound from a new turntable usually means no phono preamp. Is there a PHONO/LINE switch on yours? #vinyl #turntable #hifi #records", "Un tocadiscos que suena bajo y flojo suele ir sin previo de phono. ¿El tuyo tiene interruptor PHONO/LINE? #vinilo #tocadiscos #hifi #discos"),
 "page": PAGE["check-compatibility"]}

S["tvamp"] = {
 "title": T("How to connect a TV to a stereo amp", "Cómo conectar la tele a un ampli estéreo"),
 "q": T("r=check&s=tv&bx=cambridge-audio-axa25&sp=polk-audio-monitor-xt20&m=3&co=US", "r=check&s=tv&bx=cambridge-audio-axa25&sp=polk-audio-monitor-xt20&m=3&co=ES"),
 "scenes": [
  {"k": "hook", "big": T("Great amp.\nNew TV.\n*No socket*\nin common.", "Buen ampli.\nTele nueva.\n*Ninguna toma*\nen común."), "fs": 124, "emoji": "🤷", "ey": 900, "es": 300, "say": [T("Great amplifier, new TV, and no socket in common.", "Buen amplificador, tele nueva, y ninguna toma en común.")]},
  {"k": "tool", "head": T("It finds the *missing box*", "Encuentra la *pieza que falta*"),
   "say": [T("I pick TV, my amp, and my speakers.", "Elijo tele, mi ampli, y mis altavoces."), T("The amp only has analogue inputs. So you need a {dack|DAC} in between.", "El ampli solo tiene entradas analógicas. Hace falta un {dac|DAC} en medio.")],
   "do": [["cut", None, "#ga [data-q=box]", 1, "top"], ["see", .7, T("text:TV → Cambridge", "text:Tele → Cambridge"), 1.12, "top"], ["must", .8, T("This amplifier only has analogue inputs. You need a DAC between them", "Este amplificador solo tiene entradas analógicas. Hace falta un DAC en medio")], ["ring", 1.0, T("text:Needs one more thing This", "text:Falta una cosa más Este")], ["unring", 2]]},
  {"k": "draw", "head": T("Copy this chain", "Copia esta cadena"), "chain": {"top": 470, "nodes": [{"l": T("TV", "Tele")}, {"l": "DAC", "via": T("optical cable", "cable óptico"), "hot": 1, "at": .2}, {"l": T("Stereo amp", "Ampli estéreo"), "via": T("RCA cable", "cable RCA"), "at": 1.0}, {"l": T("Your speakers", "Tus altavoces"), "via": T("speaker wire", "cable de altavoz"), "at": 1.4}]},
   "say": [T("Optical cable from the TV to the {dack|DAC}.", "Cable óptico, de la tele al {dac|DAC}."), T("{R C A|RCA} cable to the amp. Done.", "Cable {erre ce a|RCA} al ampli. Y listo.")]},
  {"k": "draw", "head": T("Before you buy", "Antes de comprar"), "list": [{"l": T("TV has an *optical* output?", "¿La tele tiene salida *óptica*?"), "m": "ok"}, {"l": T("Set TV audio to *PCM*", "Pon el audio en *PCM*"), "m": "ok"}],
   "say": [T("Check that your TV has an optical output.", "Mira si tu tele tiene salida óptica."), T("And set its sound to {P C M|PCM}.", "Y pon su sonido en {pe ce eme|PCM}.")]},
  end("Check *your*\ngear", "Comprueba\n*tus* aparatos", "Check your own gear, at", "Comprueba tus aparatos, en")],
 "post": T("Old amp + new TV = one small box. Save this chain. What amp are you keeping? #hifi #stereo #tv #vintageaudio", "Ampli de siempre + tele nueva = una cajita. Guarda esta cadena. ¿Qué ampli conservas? #hifi #estereo #tele #audio"),
 "page": PAGE["check-compatibility"]}

S["centre"] = {
 "title": T("Do you need a centre speaker?", "¿Necesitas un altavoz central?"),
 "q": "r=upgrade&rk=stereo&rg=amp_1__~front_2__&ak=center",
 "scenes": [
  {"k": "hook", "big": T("Need a *centre*\nspeaker?", "¿Necesitas un\naltavoz *central*?"), "fs": 104, "y": 180, "room": {"sofa": FREE, "seats": 1, "items": [*FRONT, {**CEN, "at": .5}]}, "say": [T("Do you really need a centre speaker?", "¿De verdad necesitas un altavoz central?")]},
  {"k": "tool", "head": T("Stereo amp: *no*", "Ampli estéreo: *no*"),
   "say": [T("With a stereo amplifier, no. It cannot use one.", "Con un amplificador estéreo, no. No puede usarlo."), T("Try the speech mode first. It's free.", "Prueba antes el modo de voz. Es gratis.")],
   "do": [["cut", None, ANS, 1, "top"], ["must", .1, T("A stereo amplifier cannot use a centre speaker.", "Un amplificador estéreo no puede usar un altavoz central.")], ["see", 1.0, T("text:Try first, free", "text:Primero, gratis"), 1.05, "top"]]},
  {"k": "tool", "head": T("Cinema receiver: *maybe*", "Receptor de cine: *quizá*"),
   "say": [T("Now I switch to a home cinema receiver.", "Ahora cambio a un receptor de cine."), T("It helps when people sit off to the side, or effects drown the voices.", "Ayuda si alguien se sienta de lado, o si los efectos tapan las voces.")],
   "do": [["tap", .5, B("rk", "cinema")], ["see", 1.0, ANS, 1, "top"], ["must", 1.1, T("A centre speaker helps when people sit off to the side", "Un altavoz central ayuda si alguien se sienta de lado")]]},
  {"k": "draw", "head": T("Who gains the most", "Quién gana más"), "room": {"sofa": FREE, "seats": 1, "items": [*FRONT, CEN]}, "say": [T("Alone in the middle, you gain little. At the ends of the sofa, a lot.", "Solo y en el centro, ganas poco. En los extremos del sofá, mucho.")]},
  end("Ask for *your*\nsystem", "Pregunta por\n*tu* sistema", "Ask about yours, at", "Pregunta por el tuyo, en")],
 "post": T("Middle seat: little gain. Ends of the sofa: a lot. Where do you sit? #hometheater #centerspeaker #homecinema #audio", "En el centro: poca mejora. En los extremos: mucha. ¿Tú dónde te sientas? #cineencasa #altavozcentral #homecinema #audio"),
 "page": PAGE["upgrade"]}

_AT = "r=upgrade&rk=cinema&rg=avr_1_denon-avr-x1800h_~front_2__~center_1__~surr_2__~sub_1__&ak=atmos"
S["atmos"] = {
 "title": T("Is Atmos worth it in your room?", "¿Merece la pena Atmos en tu sala?"),
 "q": _AT,
 "scenes": [
  {"k": "hook", "big": T("Want *Atmos*?\nLook up first.", "¿Quieres *Atmos*?\nMira al techo."), "fs": 134, "emoji": "👆", "ey": 760, "es": 360, "say": [T("Want Dolby Atmos? Look at your ceiling first.", "¿Quieres Dolby Atmos? Mira antes tu techo.")]},
  {"k": "tool", "head": T("Speakers *in the ceiling*?", "¿Altavoces *en el techo*?"),
   "say": [T("It asks one thing. Can you mount speakers in the ceiling?", "Pregunta una cosa. ¿Puedes poner altavoces en el techo?"), T("I say no.", "Digo que no.")],
   "do": [["cut", None, ANS, 1, "top"], ["see", .5, "#ga .adv3 [data-q=ceil]", 1.12], ["tap", 1.3, "#ga .adv3 " + B("ceil", "no")[4:]]]},
  {"k": "tool", "head": T("Then: *don't buy*", "Entonces: *no compres*"),
   "say": [T("Then don't start there. Without the ceiling, the effect is weak.", "Entonces no empieces por ahí. Sin el techo, el efecto es débil.")],
   "do": [["see", None, ANS, 1, "top"], ["must", .1, T("Without speakers in or on the ceiling the effect is weak.", "Sin altavoces en el techo el efecto es débil.")]], "tail": .3},
  {"k": "tool", "head": T("Ceiling is fine?\n*Two* are enough", "¿El techo sirve?\nCon *dos* basta"),
   "say": [T("If the ceiling is fine, two height speakers are enough to start.", "Si el techo sirve, con dos altavoces de altura basta para empezar.")],
   "do": [["tap", .3, B("ceil", "yes")], ["see", .6, ANS, 1, "top"], ["must", .8, T("Two are enough to start.", "Con dos basta para empezar.")]], "tail": .4},
  {"k": "draw", "head": T("The right *order*", "El *orden* correcto"), "list": [{"l": T("Front and centre", "Frontales y central"), "m": "ok"}, {"l": T("Speakers beside you", "Altavoces a los lados"), "m": "ok"}, {"l": T("*Then* the ceiling", "*Después*, el techo"), "m": "ok"}],
   "say": [T("The order is: front,", "El orden es: delante,"), T("then the sides,", "luego los lados,"), T("and only then, the ceiling.", "y solo después, el techo.")]},
  end("Is *your* room\nready?", "¿Está lista\n*tu* sala?", "Ask about your room, at", "Pregunta por tu sala, en")],
 "post": T("Atmos starts at the ceiling, not at the shop. Could you mount two up there? #dolbyatmos #hometheater #homecinema #surroundsound", "Atmos empieza en el techo, no en la tienda. ¿Podrías poner dos ahí arriba? #dolbyatmos #cineencasa #homecinema #sonido"),
 "page": PAGE["speaker-layouts"]}

S["keep"] = {
 "title": T("An audio tool that tells you NOT to buy", "Una herramienta de audio que te dice que NO compres"),
 "q": "r=upgrade&rk=stereo&rg=amp_1__~front_2__",
 "scenes": [
  {"k": "hook", "big": T("Should I\nupgrade?\n*It said no.*", "¿Cambio mi\nequipo?\n*Me dijo que no.*"), "fs": 136, "emoji": "🙅", "ey": 850, "es": 330, "say": [T("I asked if I should upgrade my hi-fi. It said no.", "Pregunté si debía cambiar mi equipo. Me dijo que no.")]},
  {"k": "tool", "head": T("I ask: *upgrade?*", "Pregunto: *¿lo cambio?*"),
   "say": [T("I have an amp and two speakers. I tap, should I upgrade at all?", "Tengo un ampli y dos altavoces. Pulso, ¿merece la pena cambiar algo?")],
   "do": [["cut", None, "#ga [data-q=rk]", 1, "top"], ["tap", .8, B("ask", "worth")]]},
  {"k": "tool", "head": T("Happy? *9 out of 10*", "¿Contento? *9 de 10*"),
   "say": [T("How happy am I with it? Nine out of ten.", "¿Estoy contento con él? Nueve de diez.")],
   "do": [["open", None, T("#ga details:has([data-q=sat0])", "#ga details:has([data-q=sat0])")], ["tap", .7, B("sat0", 9)]]},
  {"k": "tool", "head": T("*Nothing* to sell you", "*Nada* que venderte"),
   "say": [T("You like what you have. So it doesn't look for something to sell you.", "Te gusta lo que tienes. Así que no busca qué venderte."), T("Cost of the upgrade: zero.", "Coste de la mejora: cero.")],
   "do": [["tap", None, GO], ["see", .3, ANS, 1, "top"], ["must", .4, T("You like what you have, so we do not look for something to sell you.", "Te gusta lo que tienes, así que no buscamos qué venderte.")], ["see", .95, CASH, 1.25], ["ring", 1.2, T("text:$0", "text:0 €")]], "tail": .4},
  {"k": "draw", "head": T("Why it can say *no*", "Por qué puede decir *no*"), "list": [{"l": T("No buy buttons in the advisor", "Sin botones de compra en el asesor"), "m": "ok"}, {"l": T("Commission never changes the order", "La comisión no cambia el orden"), "m": "ok"}, {"l": T("A source next to every fact", "Una fuente junto a cada dato"), "m": "ok"}],
   "say": [T("The advisor has no buy buttons.", "El asesor no tiene botones de compra."), T("No commission changes the order.", "Ninguna comisión cambia el orden."), T("And there is a source next to every fact.", "Y hay una fuente junto a cada dato.")]},
  end("Should *you*\nupgrade?", "¿Y *tú*,\ndebes cambiar?", "Ask it yourself, at", "Pregúntaselo tú, en")],
 "post": T("The best upgrade is sometimes none. How happy are you with yours, 1 to 10? #hifi #stereo #audiophile #upgrade", "A veces la mejor mejora es ninguna. ¿Qué nota le das a tu equipo, del 1 al 10? #hifi #estereo #audiofilo #altavoces"),
 "page": PAGE["upgrade"]}

S["owned"] = {
 "title": T("Already own the speakers? Don't pay twice", "¿Ya tienes los altavoces? No pagues dos veces"),
 "q": T("r=build&co=US&g=music&b=1000", "r=build&co=ES&g=music&b=1000"),
 "scenes": [
  {"k": "hook", "big": T("You *already own*\nhalf of it.", "Ya *tienes*\nla mitad."), "fs": 140, "emoji": "🔒", "ey": 780, "es": 360, "say": [T("You probably already own half of your next hi-fi.", "Seguramente ya tienes la mitad de tu próximo equipo.")]},
  {"k": "tool", "head": T("A full system", "Un equipo completo"),
   "say": [T("A full system, amp and speakers, about six hundred.", "Un equipo completo, ampli y altavoces, unos seiscientos.")],
   "do": [["cut", None, "#ga .sys", 1, "top"], ["see", .4, TOT, 1.05], ["must", .5, T("Total: ≈ $623 (estimate)", "Total: ≈ 584 € (estimado)")]]},
  {"k": "tool", "head": T("“*I already own this*”", "«*Ya lo tengo*»"),
   "say": [T("But I have those speakers at home. I tap, I already own this.", "Pero esos altavoces ya los tengo en casa. Pulso, ya lo tengo."), T("Locked. It keeps them, and stops counting them.", "Bloqueados. Los conserva, y deja de contarlos.")],
   "do": [["tap", .7, "#ga .sys .lk >> 4"], ["must", 1.2, T("yours, not counted", "tuyo, no se cuenta")], ["see", 1.1, T("text:yours, not counted", "text:tuyo, no se cuenta"), 1.1], ["ring", 1.55, TOT]], "tail": .4},
  {"k": "draw", "head": T("What you really pay", "Lo que pagas de verdad"), "note": NOTE2, "vs": [{"l": T("Everything new", "Todo nuevo"), "v": T("≈ $623", "≈ 584 €"), "s": T("Amp + speakers", "Ampli + altavoces")}, {"l": T("Keeping your speakers", "Con tus altavoces"), "v": T("≈ $344", "≈ 322 €"), "s": T("Only the amp", "Solo el ampli"), "at": .4}],
   "say": [T("Same system. Now you pay for the amplifier only.", "El mismo equipo. Ahora solo pagas el amplificador.")]},
  end("Lock what\nyou *own*", "Bloquea lo\nque *tienes*", "Build around what you have, at", "Monta el equipo con lo que ya tienes, en")],
 "post": T("Lock what you own, pay only for the rest. What are you never selling? #hifi #speakers #stereo #vinyl", "Bloquea lo que ya tienes y paga solo el resto. ¿Qué no venderías nunca? #hifi #altavoces #estereo #vinilo"),
 "page": PAGE["build-a-system"]}

S["addsub"] = {
 "title": T("Do you need a subwoofer for music?", "¿Necesitas un subwoofer para música?"),
 "q": "r=upgrade&rk=stereo&rg=amp_1__~front_2__&ak=sub&u=music",
 "scenes": [
  {"k": "hook", "big": T("Subwoofer\nfor *music*:\nyes or no?", "Subwoofer\npara *música*:\n¿sí o no?"), "fs": 146, "art": "wave", "say": [T("A subwoofer, just for music. Yes or no?", "Un subwoofer, solo para música. ¿Sí o no?")]},
  {"k": "tool", "head": T("First answer: *yes*", "Primera respuesta: *sí*"),
   "say": [T("For two normal speakers, yes. It adds the lowest notes they can't play.", "Con dos altavoces normales, sí. Añade las notas más graves que ellos no llegan a dar.")],
   "do": [["cut", None, ANS, 1, "top"], ["must", .1, T("Yes. A subwoofer adds the lowest notes", "Sí. Un subwoofer añade las notas más graves")], ["ring", .3, "#ga .adv3 .tot >> 0"], ["unring", 1]]},
  {"k": "tool", "head": T("Then I add *neighbours*", "Pero añado *vecinos*"),
   "say": [T("Then I say one more thing. My neighbours are close.", "Entonces digo una cosa más. Tengo vecinos cerca."), T("Now it says no. You would keep it turned down anyway.", "Ahora dice que no. Lo tendrías siempre bajo.")],
   "do": [["open", None, "#ga details:has([data-q=nb])"], ["tap", .8, B("nb", "yes")], ["see", 1.0, ANS, 1, "top"], ["must", 1.1, T("Not with close neighbours.", "Con vecinos cerca, no.")], ["ring", 1.25, "#ga .adv3 .tot >> 0"]], "tail": .4},
  {"k": "draw", "head": T("Free instead", "Gratis, en su lugar"), "room": {"sofa": {"x": 450, "y": 742, "to": [{"x": 450, "y": 640, "at": 1.2}]}, "items": [{"l": "L", "x": 220, "y": 210, "to": [{"x": 220, "y": 130, "at": .4}]}, {"l": "R", "x": 680, "y": 210, "to": [{"x": 680, "y": 130, "at": .4}]}]},
   "say": [T("Instead: move the speakers ten centimetres closer to the wall.", "En su lugar: acerca los altavoces diez centímetros a la pared."), T("Or your seat forward, a little.", "O adelanta un poco tu asiento.")]},
  end("One detail\n*changes it all*", "Un detalle\n*lo cambia todo*", "Tell it your details, at", "Cuéntale tus detalles, en")],
 "post": T("Yes, until the neighbours come in. Sub or no sub for music? #subwoofer #hifi #stereo #bass", "Sí, hasta que aparecen los vecinos. ¿Sub o sin sub para música? #subwoofer #hifi #estereo #graves"),
 "page": PAGE["upgrade"]}

S["lipsync"] = {
 "title": T("Lips and sound don't match? Fix it in a minute", "¿La voz no cuadra con los labios? Arréglalo"),
 "q": "r=fix",
 "scenes": [
  {"k": "hook", "big": T("Lips move.\nSound comes\n*later*.", "Mueve los labios.\nLa voz llega\n*tarde*."), "fs": 128, "emoji": "👄", "ey": 830, "es": 330, "say": [T("Lips move, and the voice comes later?", "¿Mueve los labios, y la voz llega tarde?")]},
  {"k": "tool", "head": T("Step 1: *reset* it", "Paso 1: *a cero*"),
   "say": [T("Pick, lips and sound don't match.", "Elige, los labios y el sonido no coinciden."), T("First, find {A V|AV} sync, and set it to zero or auto.", "Primero, busca sincronización de audio, y ponla en cero o en automático.")],
   "do": [["cut", None, "#ga [data-q=what]", 1, "top"], ["tap", .6, B("what", "sync")], ["see", 1.0, T("text:Step 1", "text:Paso 1"), 1.12, "top"], ["must", 1.05, T("Reset the audio delay", "Reinicia el retardo de audio")]]},
  {"k": "tool", "head": T("Early or late?", "¿Antes o después?"),
   "say": [T("No change? The next step depends on the direction.", "¿Igual? El siguiente paso depende del sentido."), T("Sound before the picture, add delay. Sound after it, delay can't help.", "Si el sonido llega antes, añade retardo. Si llega después, el retardo no sirve.")],
   "do": [["tap", .3, "#ga .opt .same"], ["see", .7, T("text:Step 2", "text:Paso 2"), 1.12, "top"], ["must", .9, "20 ms"]]},
  {"k": "draw", "head": T("Sound *late*? Look here", "¿Sonido *tarde*? Mira esto"), "list": [{"l": T("Change PCM / Passthrough", "Cambia PCM / Passthrough"), "m": "n"}, {"l": T("Take *Bluetooth* out", "Quita el *Bluetooth*"), "m": "n"}, {"l": T("Try another app", "Prueba otra aplicación"), "m": "n"}],
   "say": [T("Late? Switch the TV's audio format.", "¿Tarde? Cambia el formato de audio de la tele."), T("Take Bluetooth out of the chain. It always adds delay.", "Quita el {blutuz|Bluetooth}. Siempre añade retardo."), T("And try another app.", "Y prueba otra aplicación.")]},
  end("Five steps,\n*in order*", "Cinco pasos,\n*en orden*", "All five are at", "Los cinco están en")],
 "post": T("Sound late? Delay can't fix it, but removing Bluetooth might. Which app does it to you? #tv #soundbar #lipsync #tvtips", "¿Sonido tarde? El retardo no lo arregla, quitar el Bluetooth quizá sí. ¿Con qué app te pasa? #tele #barradesonido #trucos #cineencasa"),
 "page": PAGE["fix-sound-problem"]}

S["oneside"] = {
 "title": T("One speaker quieter? The cable swap test", "¿Un altavoz suena menos? La prueba del cable"),
 "q": "r=fix",
 "scenes": [
  {"k": "hook", "big": T("One speaker\n*quieter*?\n30-second test.", "¿Un altavoz\nsuena *menos*?\nPrueba rápida."), "fs": 126, "art": "wave", "say": [T("One speaker quieter than the other? Swap two cables.", "¿Un altavoz suena menos que el otro? Cruza dos cables.")]},
  {"k": "tool", "head": T("*Power off* first", "Primero, *apaga*"),
   "say": [T("Pick, left and right are uneven.", "Elige, izquierda y derecha desiguales."), T("Power off. Then swap the two speaker cables at the amplifier.", "Apaga. Luego cruza los dos cables de altavoz en el amplificador.")],
   "do": [["cut", None, "#ga [data-q=what]", 1, "top"], ["tap", .6, B("what", "lr")], ["see", 1.0, T("text:Step 1", "text:Paso 1"), 1.12, "top"], ["must", 1.05, T("Swap left and right at the amplifier", "Cruza izquierda y derecha en el amplificador")]]},
  {"k": "draw", "head": T("The fault *moved*?", "¿El fallo *se movió*?"), "room": {"sofa": FREE, "items": [{"l": "L", "x": 230, "y": 170}, {"l": "R", "x": 670, "y": 170}], "zone": [{"x": 230, "y": 170, "r": 150, "off": .4}, {"x": 670, "y": 170, "r": 150, "at": .45}]},
   "say": [T("If the quiet side changes, the speakers are fine. The fault comes before them.", "Si cambia el lado que falla, los altavoces están bien. El fallo viene de antes.")]},
  {"k": "draw", "head": T("It *stayed*?", "¿*Sigue* igual?"), "list": [{"l": T("Moved: source, amp or settings", "Se movió: fuente, ampli o ajustes"), "m": "ok"}, {"l": T("Stayed: speaker, cable or place", "Sigue: altavoz, cable o sitio"), "m": "no"}],
   "say": [T("It moved? Look at the source, the amp, and the balance.", "¿Se movió? Mira la fuente, el ampli, y el balance."), T("It stayed? Then it's the speaker, or where it stands.", "¿Sigue ahí? Entonces es el altavoz, o su sitio.")]},
  end("Find it before\nyou *pay*", "Encuéntralo antes\nde *pagar*", "All four tests are at", "Las cuatro pruebas están en")],
 "post": T("Swap the cables before you blame the speaker. Did the fault move? #hifi #stereo #speakers #repair", "Cruza los cables antes de culpar al altavoz. ¿Se movió el fallo? #hifi #estereo #altavoces #reparar"),
 "page": PAGE["fix-sound-problem"]}

S["closer"] = {
 "title": T("The free upgrade: sit closer", "La mejora gratis: siéntate más cerca"),
 "q": T("r=check&s=line&bx=denon-pma-600ne&sp=polk-audio-monitor-xt20&m=4&co=US", "r=check&s=line&bx=denon-pma-600ne&sp=polk-audio-monitor-xt20&m=4&co=ES"),
 "facts": [["drive", "denon-pma-600ne", "polk-audio-monitor-xt20", 4, "mid", [93, 101, 95]], ["drive", "denon-pma-600ne", "polk-audio-monitor-xt20", 2, "mid", [99, 104, 95]]],
 "scenes": [
  {"k": "hook", "big": T("Double your watts.\n*For free.*", "Duplica tus vatios.\n*Gratis.*"), "fs": 104, "y": 180, "room": {"sofa": {"x": 450, "y": 742, "to": [{"x": 450, "y": 520, "at": .55}]}, "items": FRONT}, "say": [T("Here is how to double your watts, for free. Move the sofa.", "Así duplicas tus vatios, gratis. Mueve el sofá.")]},
  {"k": "tool", "head": T("At *4 metres*", "A *4 metros*"),
   "say": [T("At four metres, this amp is probably loud enough.", "A cuatro metros, este ampli probablemente llega.")],
   "do": [["cut", None, "text:Denon PMA-600NE → Polk", 1.12, "top"], ["must", .1, "93–101 dB"], ["ring", .4, T("text:Fits, with a condition Probably", "text:Encaja, con una condición Probablemente")], ["unring", 1]]},
  {"k": "tool", "head": T("Now *2 metres*", "Ahora a *2 metros*"),
   "say": [T("I change one number. Two metres.", "Cambio un número. Dos metros."), T("Same amp, same speakers. Now there is room to spare.", "Mismo ampli, mismos altavoces. Ahora va sobrado.")],
   "do": [["open", None, "#ga details:has([data-q=dist])"], ["tap", .7, B("dist", 2)], ["see", 1.0, "text:Denon PMA-600NE → Polk", 1.12, "top"], ["must", 1.1, "99–104 dB"], ["ring", 1.4, T("text:Fits Loud enough", "text:Encaja Suena de sobra")]], "tail": .3},
  {"k": "draw", "head": T("What *closer* gives you", "Lo que ganas *cerca*"), "meter": {"need": 95, "needl": T("lively room: 95 dB", "salón animado: 95 dB"), "needAt": .2, "lo": 82, "hi": 108, "rows": [{"l": T("4 metres", "4 metros"), "a": 93, "b": 101, "v": "93–101 dB", "c": "#ff7a1a"}, {"l": T("2 metres", "2 metros"), "a": 99, "b": 104, "v": "99–104 dB", "at": .3}]},
   "say": [T("Three to six decibels more. For that, you would need two to four times the watts.", "De tres a seis decibelios más. Con vatios, necesitarías entre el doble y el cuádruple.")]},
  end("Try *your*\ndistance", "Prueba *tu*\ndistancia", "Type your own distance, at", "Escribe tu distancia, en")],
 "post": T("Half the distance beats double the watts. How far do you sit? #hifi #speakers #amplifier #audiotips", "La mitad de distancia gana al doble de vatios. ¿A cuánto te sientas tú? #hifi #altavoces #amplificador #audio"),
 "page": PAGE["can-my-amp-drive-my-speakers"]}


# ---- filled from the tool, see auto.py ----
HOLD = {"Polk Audio Signature Elite ES10 Subwoofer": "the catalogue has the price of the ES10 satellite speakers ($249 a pair); polkaudio.com shows $699 for the subwoofer, 29 Dec 2026"}
_GOAL = {"movies": T("films", "cine"), "music": T("music", "música"), "both": T("films and music", "cine y música")}
_CUR = {"GB": ("£", "pounds"), "US": ("$", "dollars")}


def make_duel(d):
    """Two budgets, one question, the answers as the tool gave them. Adds the topic to S."""
    c, word = _CUR[d["co"]]
    m = lambda v: T(f"{c}{v:,}", f"{v} €")
    n = lambda x: float("".join(z for z in x.replace(",", "") if z.isdigit() or z == ".") or 0)
    lo, hi, A, B_ = m(d["lo"]), m(d["hi"]), {}, {}
    for l in ("en", "es"):
        A[l], B_[l] = d[l]["lo"], d[l]["hi"]
    what = lambda x: T(x["en"]["what"].split(" · ")[0], x["es"]["what"].split(" · ")[0])
    summ = lambda x: T(x["en"]["sum"], x["es"]["sum"])
    say = lambda x: T(f"{what(x)['en']}, for about {n(x['en']['sum']):.0f} {word}.", f"{what(x)['es']}, por unos {n(x['es']['sum']):.0f} euros.")
    head = lambda x: T(f"It spends\n*{x['en']['sum']}*", f"Gasta\n*{x['es']['sum']}*")
    g = _GOAL[d["goal"]]
    S[d["id"]] = {
        "title": T(f"{lo['en']} or {hi['en']} for {g['en']}: what changes?", f"{lo['es']} o {hi['es']} para {g['es']}: ¿qué cambia?"),
        "q": T(f"r=build&co={d['co']}&c={'GBP' if d['co'] == 'GB' else 'USD'}&g={d['goal']}&b={d['lo']}", f"r=build&co=ES&c=EUR&g={d['goal']}&b={d['lo']}"),
        "scenes": [
            {"k": "hook", "big": T(f"*{lo['en']}*\nor *{hi['en']}*\nfor {g['en']}?", f"¿*{lo['es']}*\no *{hi['es']}*\npara {g['es']}?"), "fs": 140, "art": "wave",
             "say": [T(f"{d['lo']} {word}, or {d['hi']}, for {g['en']}. What changes?", f"{d['lo']} euros, o {d['hi']}, para {g['es']}. ¿Qué cambia?")]},
            {"k": "tool", "head": head(A), "say": [T(f"With {d['lo']}.", f"Con {d['lo']}."), say(A)],
             "do": [["cut", None, "#ga .sys", 1, "top"], ["must", .1, *[T(*z) for z in [(A["en"]["total"], A["es"]["total"])]]], ["see", 1.4, TOT, 1.05], ["ring", 1.7, TOT], ["unring", 2]], "tail": .5},
            {"k": "tool", "head": head(B_), "say": [T(f"Now I type {d['hi']}.", f"Ahora escribo {d['hi']}."), say(B_)],
             "do": [["type", .5, "#ga [data-q=budget] input", str(d["hi"])], ["see", 1.0, "#ga .sys", 1, "top"], ["must", 1.2, T(B_["en"]["total"], B_["es"]["total"])], ["see", 1.45, TOT, 1.05], ["ring", 1.75, TOT], ["unring", 2]], "tail": .5},
            {"k": "draw", "head": T("The real difference", "La diferencia real"), "note": T("Totals as the tool gave them. ≈ = converted estimate", "Totales tal como los dio la herramienta. ≈ = estimado"),
             "vs": [{"l": T(f"Budget {lo['en']}", f"Presupuesto {lo['es']}"), "v": summ(A), "s": what(A)}, {"l": T(f"Budget {hi['en']}", f"Presupuesto {hi['es']}"), "v": summ(B_), "s": what(B_), "at": .4}],
             "say": [T("Your budget is a limit here, not a target.", "Aquí tu presupuesto es un límite, no un objetivo.")]},
            end("What would it\npick for *you*?", "¿Qué elegiría\npara *ti*?", "Try your own budget, at", "Prueba con tu presupuesto, en")],
        "post": T(f"{lo['en']} or {hi['en']} for {g['en']}? The tool's totals: {A['en']['sum']} and {B_['en']['sum']}. What would you spend? #hifi #hometheater #speakers #audio", f"¿{lo['es']} o {hi['es']} para {g['es']}? Los totales de la herramienta: {A['es']['sum']} y {B_['es']['sum']}. ¿Tú cuánto gastarías? #hifi #cineencasa #altavoces #audio"),
        "page": PAGE["build-a-system"]}


import json as _j
from pathlib import Path as _P
if (_P(__file__).with_name("auto.json")).exists():
    for _d in _j.loads(_P(__file__).with_name("auto.json").read_text(encoding="utf-8")):
        make_duel(_d)
