"""Audio setup builder (Ash approved 22.12.2026): /es|en/audio-setup, and /he/audio-setup since 26.12.2026.

Visitor picks a source, what it feeds and a budget; gets up to 3 working chains (products, cables, total) plus a share link and a
share image. Only audiophile_picks that pass CG._ok (COMMISSION RULE) are used; a chain with a missing pick is dropped.
Connectors below were checked on maker/retailer pages on 22.12.2026. New product: verify its inputs/outputs before adding it.
Mini 300 is only paired with DACs that have their own volume control.
"""
import html
import json
import urllib.parse

from webgen import chifi_guide as CG

PATH = "audio-setup"
K5, SU1, DX1, ZH3, DX5, E50 = "1005004727685206", "1005005438434497", "1005012303471280", "1005010016597390", "1005009227635103", "1005010524142461"
MAC, FC4, W4 = "1005012129626510", "1005009094595686", "1005010652027558"
NS10, NS01, A07P, A07M, V3, ZA3, M300 = "32908878529", "1005009147083668", "1005008652004939", "1005006082895467", "1005005605031795", "1005006345602998", "1005010292424889"
X4, P7 = "1005003008890205", "1005009605153631"

# id: (short name, es, en)
INFO = {
    K5: ("Fosi Audio K5 Pro", "DAC y ampli de auriculares: USB-C y óptica; salidas de 3,5 mm y RCA", "DAC and headphone amp: USB-C and optical in; 3.5 mm and RCA out"),
    SU1: ("SMSL SU-1", "DAC: USB y óptica; salida RCA, sin salida de auriculares", "DAC: USB and optical in; RCA out, no headphone output"),
    DX1: ("Topping DX1 II", "DAC y ampli de auriculares: USB-C y óptica; 3,5 mm, 4,4 mm y RCA", "DAC and headphone amp: USB-C and optical in; 3.5 mm, 4.4 mm and RCA out"),
    ZH3: ("Fosi Audio ZH3", "DAC, ampli de auriculares y previo: USB, óptica y RCA; 6,35 mm y 4,4 mm", "DAC, headphone amp and preamp: USB, optical and RCA in; 6.35 mm and 4.4 mm out"),
    DX5: ("Topping DX5 II", "DAC y ampli de auriculares: USB, óptica y Bluetooth; 6,35 mm, 4,4 mm y RCA", "DAC and headphone amp: USB, optical and Bluetooth in; 6.35 mm, 4.4 mm and RCA out"),
    E50: ("Topping E50 II", "DAC con volumen: USB-C, óptica y Bluetooth; salidas RCA y TRS", "DAC with volume control: USB-C, optical and Bluetooth in; RCA and TRS out"),
    MAC: ("iBasso Jr. Macaron", "Adaptador USB-C: salidas de 3,5 mm y 4,4 mm", "USB-C dongle: 3.5 mm and 4.4 mm out"),
    FC4: ("HiBy FC4", "Adaptador USB: salidas de 3,5 mm y 4,4 mm", "USB dongle: 3.5 mm and 4.4 mm out"),
    W4: ("HiBy W4", "Receptor Bluetooth y DAC USB con batería: 3,5 mm y 4,4 mm", "Bluetooth receiver and USB DAC with battery: 3.5 mm and 4.4 mm out"),
    NS10: ("Nobsound NS-10G PRO", "Mini amplificador estéreo: Bluetooth y entrada AUX", "Mini stereo amp: Bluetooth and AUX in"),
    NS01: ("Nobsound NS-01G MAX", "Amplificador estéreo: Bluetooth y entrada AUX de 3,5 mm", "Stereo amp: Bluetooth and 3.5 mm AUX in"),
    A07P: ("AIYIMA A07 Pro", "Amplificador estéreo: Bluetooth y RCA, con graves y agudos", "Stereo amp: Bluetooth and RCA in, with bass and treble"),
    A07M: ("AIYIMA A07 MAX", "Amplificador estéreo con entrada RCA", "Stereo amp with RCA in"),
    V3: ("Fosi Audio V3", "Amplificador estéreo con entrada RCA", "Stereo amp with RCA in"),
    ZA3: ("Fosi Audio ZA3", "Amplificador estéreo: entradas RCA y balanceada", "Stereo amp: RCA and balanced in"),
    M300: ("Topping Mini 300", "Etapa de potencia: entradas RCA y TRS balanceada", "Power amp: RCA and balanced TRS in"),
    X4: ("Fosi Audio Box X4", "Previo de phono MM: salidas RCA y de auriculares de 3,5 mm", "MM phono preamp: RCA and 3.5 mm headphone out"),
    P7: ("Nobsound P7", "Previo de phono a válvulas para cápsulas MM: salida RCA", "Tube phono preamp for MM cartridges: RCA out"),
}
HE = {   # Hebrew one-liners (26.12.2026), same facts as INFO
    K5: "DAC ומגבר אוזניות: כניסות USB-C ואופטית, יציאות 3.5 מ״מ ו-RCA",
    SU1: "DAC: כניסות USB ואופטית, יציאת RCA, בלי יציאת אוזניות",
    DX1: "DAC ומגבר אוזניות: כניסות USB-C ואופטית, יציאות 3.5 מ״מ, 4.4 מ״מ ו-RCA",
    ZH3: "DAC, מגבר אוזניות וקדם מגבר: כניסות USB, אופטית ו-RCA, יציאות 6.35 ו-4.4 מ״מ",
    DX5: "DAC ומגבר אוזניות: USB, אופטית ובלוטות׳, יציאות 6.35 מ״מ, 4.4 מ״מ ו-RCA",
    E50: "DAC עם שליטה בעוצמה: USB-C, אופטית ובלוטות׳, יציאות RCA ו-TRS",
    MAC: "מתאם USB-C: יציאות 3.5 ו-4.4 מ״מ",
    FC4: "מתאם USB: יציאות 3.5 ו-4.4 מ״מ",
    W4: "מקלט בלוטות׳ ו-DAC עם סוללה: יציאות 3.5 ו-4.4 מ״מ",
    NS10: "מגבר סטריאו קטן: בלוטות׳ וכניסת AUX",
    NS01: "מגבר סטריאו: בלוטות׳ וכניסת AUX 3.5 מ״מ",
    A07P: "מגבר סטריאו: בלוטות׳ ו-RCA, עם כיוון בס וטרבל",
    A07M: "מגבר סטריאו עם כניסת RCA",
    V3: "מגבר סטריאו עם כניסת RCA",
    ZA3: "מגבר סטריאו: כניסות RCA ומאוזנת",
    M300: "מגבר הספק: כניסות RCA ו-TRS מאוזנת",
    X4: "קדם פונו לראש MM: יציאות RCA ואוזניות 3.5 מ״מ",
    P7: "קדם פונו במנורות לראש MM: יציאת RCA",
}
BUDGETS = {"he": [200, 400, 700, 1000], "es": [50, 100, 200, 300], "en": [50, 100, 200, 300]}
DAC_AMP = [[K5, NS01], [SU1, V3], [K5, A07M], [DX1, ZA3], [E50, ZA3], [E50, M300], [DX5, M300]]
PHONO_AMP = [[X4, NS01], [X4, V3], [X4, A07M], [P7, ZA3]]
AMPS = [[NS10], [NS01], [V3], [A07M], [A07P], [ZA3]]
SRC = ["pc", "phone", "bt", "tv", "tt", "line"]
DST = ["hp", "bal", "pas", "act"]
CHAINS = {
    ("pc", "hp"): [[MAC], [K5], [FC4], [DX1], [ZH3], [DX5]], ("pc", "bal"): [[MAC], [FC4], [DX1], [ZH3], [DX5]],
    ("pc", "pas"): DAC_AMP, ("pc", "act"): [[K5], [SU1], [DX1], [E50], [DX5]],
    ("phone", "hp"): [[MAC], [FC4], [W4], [ZH3], [DX5]], ("phone", "bal"): [[MAC], [FC4], [W4], [ZH3], [DX5]],
    ("phone", "pas"): [x for x in DAC_AMP if DX1 not in x], ("phone", "act"): [[K5], [SU1], [E50], [DX5]],
    ("bt", "hp"): [[W4], [DX5]], ("bt", "bal"): [[W4], [DX5]],
    ("bt", "pas"): [[NS10], [NS01], [A07P], [E50, ZA3], [E50, M300]], ("bt", "act"): [[E50], [DX5]],
    ("tv", "hp"): [[K5], [DX1], [ZH3], [DX5]], ("tv", "bal"): [[DX1], [ZH3], [DX5]],
    ("tv", "pas"): DAC_AMP, ("tv", "act"): [[K5], [SU1], [DX1], [E50], [DX5]],
    ("tt", "hp"): [[X4], [X4, ZH3], [P7, ZH3]], ("tt", "bal"): [[X4, ZH3], [P7, ZH3]],
    ("tt", "pas"): PHONO_AMP, ("tt", "act"): [[X4], [P7]],
    ("line", "hp"): [[X4], [ZH3]], ("line", "bal"): [[ZH3]], ("line", "pas"): AMPS, ("line", "act"): [],
}

T = {
    "he": dict(
        title="איך מחברים ציוד אודיו: איזה DAC או מגבר חסר לך",
        h1="🔌 מה חסר לי כדי לחבר את ציוד האודיו?",
        meta="בוחרים מאיפה מגיע הסאונד, למה מחברים ומה התקציב, ורואים איזה DAC, מגבר או קדם פונו צריך, אילו כבלים דרושים וכמה עולים המכשירים.",
        lead="בוחרים מקור, יעד ותקציב ומקבלים רשימת מכשירים וכבלים. המחיר מתייחס למכשירים בלבד, בלי כבלים, משלוח ומסים.",
        q=["1. מאיפה מגיע הסאונד?", "2. למה מחברים?", "3. תקציב למכשירים בלבד"],
        src=["💻 מחשב", "📱 טלפון בכבל", "📶 טלפון בבלוטות׳", "📺 טלוויזיה", "💿 פטיפון", "🎚️ יציאת RCA או AUX"],
        dst=["🎧 אוזניות חוטיות", "🎧 אוזניות מאוזנות (4.4 מ״מ)", "🔈 רמקולים פסיביים", "🔊 רמקולים מוגברים או מגבר עם RCA"],
        psu=". המחיר כולל ספק כוח {v}",
        any="בלי הגבלה", tier=["הכי זול", "באמצע", "הכי יקר בתקציב שלך", "הדרגה הגבוהה"], see="לתוצאה", from_="החל מ-", one="האפשרות המומלצת",
        total="מכשירים בלבד", buy="למחיר העדכני", cables="הכבלים שצריך",
        cab=dict(usb="כבל USB", usbc="כבל USB-C (לאייפון עם Lightning צריך מתאם)", bt="אין צורך: בלוטות׳", opt="כבל אופטי (Toslink)", rca="כבל RCA", rcag="כבל RCA וחוט ההארקה של הפטיפון",
                 aux="כבל 3.5 מ״מ ל-RCA", line="כבל RCA או AUX, לפי היציאה שלך", spk="כבל רמקולים", hp="", bal=""),
        short=dict(usb="USB", usbc="USB-C", bt="בלוטות׳", opt="אופטי", rca="RCA", rcag="RCA + הארקה", aux="3.5 מ״מ–RCA", line="RCA או AUX", spk="כבל רמקולים", hp="שקע", bal="4.4 מ״מ"),
        notes=dict(tv="לטלוויזיה צריכה להיות יציאה אופטית. בהגדרות הסאונד שלה בוחרים PCM סטריאו.",
                   tt="מתאים לראש MM, הסוג הנפוץ. אם יש בפטיפון קדם מובנה (מתג PHONO/LINE), בחרו ״יציאת RCA או AUX״.",
                   pas="מחירי המגברים כוללים ספק כוח: בחנות בוחרים באפשרות הזו ובתקע שמתאים לישראל, כי האפשרות שמסומנת מראש מגיעה לרוב בלי ספק. כדאי לבדוק גם את העכבה של הרמקולים.",
                   act="בדקו שלרמקולים המוגברים יש כניסת RCA או AUX. אם יש להם USB או בלוטות׳, אולי לא צריך לקנות כלום.",
                   phone="מכשיר שולחני יכול לצרוך יותר זרם ממה שהטלפון נותן: אם מצורף לו ספק, השתמשו בו.",
                   hp="אם תקע האוזניות הוא 6.35 מ״מ והיציאה 3.5 מ״מ (או להפך), צריך מתאם.",
                   bal="צריך אוזניות עם כבל מאוזן 4.4 מ״מ.",
                   su1="ל-SMSL SU-1 אין שליטה בעוצמה: אם השלט של הטלוויזיה לא משנה את היציאה האופטית (וזה המצב הרגיל), מכוונים את העוצמה ברמקולים."),
        none="אין ברשימה שלנו שילוב בתקציב הזה. הזול ביותר עולה {p}.",
        nothing="לא צריך לקנות מכשיר: מספיק כבל RCA, או 3.5 מ״מ ל-RCA, לפי החיבורים שלכם.",
        copy="🔗 העתקת קישור", copied="הועתק ✓", img="", share="",
        note="המחירים נבדקו ב-{d}, בלי כבלים, משלוח ומסים, ועשויים להשתנות. החיבורים לפי דפי היצרנים והחנויות; לא בדקנו את השילובים בעצמנו. הקישורים הם קישורי שותפים: אם תקנו, נקבל עמלה קטנה בלי עלות נוספת לכם.",
        req=dict(h="📝 מעדיפים לשאול בפורום או בקבוצה?", p="ממלאים מה שיודעים ומעתיקים שאלה מסודרת. בלי קישורים ובלי פרסומת.",
                 f=[["country", "מדינה", "למשל ישראל"], ["have", "ציוד שכבר יש", "מותג ודגם"], ["use", "שימוש עיקרי", "מוזיקה, משחקים, סרטים…"]],
                 cond="חדש או יד שנייה", co=["לא משנה", "רק חדש", "גם יד שנייה"], copy="📋 העתקת השאלה", ed="נוסח השאלה (אפשר לערוך)",
                 t="מחפש עצה להרכבת מערכת אודיו", l=["מדינה", "תקציב", "מקור", "מחברים ל", "כבר יש לי", "שימוש", "חדש או יד שנייה"], q="השאלה: מה חסר לי בין השניים, ומה הייתם קונים?", fill="(להשלים)"),
        tab_h="כל השילובים במבט אחד", tab_from="מקור", guide="עוד ציוד אודיו מאליאקספרס ←",
        img_note="", strip="🔌 מה חסר לך כדי לחבר את הציוד? בודקים ב-10 שניות ←",
        cell=dict(hp="DAC עם יציאת אוזניות", bal="DAC עם יציאת 4.4 מ״מ", pas="DAC + מגבר", act="DAC עם יציאת RCA"),
        over={"bt-hp": "מקלט בלוטות׳ עם שקע אוזניות", "bt-bal": "מקלט בלוטות׳ עם 4.4 מ״מ", "bt-pas": "מגבר עם בלוטות׳", "bt-act": "DAC עם בלוטות׳",
              "tv-hp": "DAC עם כניסה אופטית ושקע", "tv-bal": "DAC אופטי עם 4.4 מ״מ", "tv-pas": "DAC אופטי + מגבר", "tv-act": "DAC עם כניסה אופטית",
              "tt-hp": "קדם פונו עם שקע אוזניות", "tt-bal": "קדם פונו + מגבר אוזניות", "tt-pas": "קדם פונו + מגבר", "tt-act": "קדם פונו",
              "line-hp": "מגבר אוזניות", "line-bal": "מגבר אוזניות 4.4 מ״מ", "line-pas": "רק מגבר", "line-act": "רק כבל"}),
    "es": dict(
        title="Configurador de audio: qué DAC o amplificador necesitas para conectar tu equipo",
        h1="🔌 ¿Qué necesito para conectar mi equipo de audio?",
        meta="Elige de dónde sale el sonido, qué quieres conectar y tu presupuesto. Verás qué DAC o amplificador necesitas, qué cables hacen falta y cuánto cuestan los equipos.",
        lead="Elige el origen, el destino y tu presupuesto. Verás los equipos y cables necesarios. El precio no incluye cables, envío ni impuestos.",
        q=["1. ¿De dónde sale el sonido?", "2. ¿Qué quieres conectar?", "3. Presupuesto solo para equipos"],
        src=["💻 PC o portátil", "📱 Móvil por cable", "📶 Móvil por Bluetooth", "📺 Televisor", "💿 Tocadiscos", "🎚️ Salida RCA o AUX"],
        dst=["🎧 Auriculares por cable", "🎧 Auriculares balanceados (4,4 mm)", "🔈 Altavoces pasivos", "🔊 Altavoces activos o ampli con RCA"],
        psu=". Precio con fuente de {v}",
        any="Sin límite", tier=["La más económica", "Intermedia", "La más cara de tu presupuesto", "Gama alta"], see="Ver resultado", from_="desde", one="Opción recomendada",
        total="Solo equipos", buy="Ver precio actual", cables="Cables que necesitas",
        cab=dict(usb="cable USB", usbc="cable USB-C (para un iPhone con Lightning, un adaptador)", bt="ninguno: Bluetooth", opt="cable óptico (Toslink)", rca="cable RCA", rcag="cable RCA y toma de tierra del tocadiscos",
                 aux="cable de 3,5 mm a RCA", line="cable RCA o AUX, según tu salida", spk="cable de altavoz", hp="", bal=""),
        short=dict(usb="USB", usbc="USB-C", bt="Bluetooth", opt="óptico", rca="RCA", rcag="RCA + tierra", aux="3,5 mm–RCA", line="RCA o AUX", spk="cable de altavoz", hp="jack", bal="4,4 mm"),
        notes=dict(tv="Tu televisor necesita salida óptica. En sus ajustes de sonido, elige PCM estéreo.",
                   tt="Vale para cápsulas MM, las más comunes. Si tu tocadiscos ya lleva previo (interruptor PHONO/LINE), elige «Salida RCA o AUX».",
                   pas="El precio de los amplificadores incluye la fuente de alimentación: en la tienda elige esa opción y el enchufe de tu país, porque la que sale marcada suele venir sin fuente. Comprueba también la impedancia de tus altavoces.",
                   act="Comprueba que tus altavoces activos tengan entrada RCA o AUX. Si tienen USB o Bluetooth, quizá no necesites nada.",
                   phone="Un equipo de sobremesa puede pedir más corriente de la que da el móvil: usa su propia fuente si la trae.",
                   hp="Si la clavija de tus auriculares es de 6,35 mm y la salida de 3,5 mm (o al revés), hace falta un adaptador.",
                   bal="Necesitas unos auriculares con cable balanceado de 4,4 mm.",
                   su1="El SMSL SU-1 no tiene control de volumen: si el mando del televisor no regula la salida óptica (lo habitual), el volumen se ajusta en los altavoces."),
        none="Con ese presupuesto no hay ninguna combinación de nuestra lista. La más económica cuesta {p}.",
        nothing="No necesitas comprar ningún aparato: basta un cable RCA o de 3,5 mm a RCA, según tus conectores.",
        copy="🔗 Copiar enlace", copied="Copiado ✓", img="🖼️ Descargar imagen", share="📤 Compartir",
        note="Precios comprobados el {d}, sin contar cables ni posibles impuestos o envío; pueden cambiar. Conexiones según las fichas de los fabricantes y tiendas; no hemos probado las combinaciones. Los enlaces son de afiliado: si compras, recibimos una pequeña comisión sin coste para ti.",
        req=dict(h="📝 ¿Prefieres preguntar en un foro o en Discord?", p="Rellena lo que sepas y copia una pregunta ordenada. El texto no lleva enlaces ni publicidad.",
                 f=[["country", "País", "p. ej. España"], ["have", "Equipo que ya tienes", "marca y modelo"], ["use", "Uso principal", "música, juegos, cine…"]],
                 cond="Nuevo o de segunda mano", co=["Me da igual", "Solo nuevo", "También segunda mano"], copy="📋 Copiar la pregunta", ed="Texto de la pregunta (puedes editarlo)",
                 t="Busco consejo para montar un equipo de audio", l=["País", "Presupuesto", "Sale de", "Quiero conectar", "Ya tengo", "Uso", "Nuevo o segunda mano"], q="Pregunta: ¿qué me falta entre los dos y qué comprarías?", fill="(completar)"),
        tab_h="Todas las combinaciones de un vistazo", tab_from="Sale de", guide="Guía: DAC y amplificadores por presupuesto →",
        img_note="Precios orientativos del {d}. Sin cables.", strip="🔌 ¿Qué necesitas para conectar tu equipo? Configúralo en 10 segundos →",
        cell=dict(hp="DAC con salida de auriculares", bal="DAC con salida de 4,4 mm", pas="DAC + amplificador", act="DAC con salida RCA"),
        over={"bt-hp": "Receptor Bluetooth con jack", "bt-bal": "Receptor Bluetooth de 4,4 mm", "bt-pas": "Amplificador con Bluetooth", "bt-act": "DAC con Bluetooth",
              "tv-hp": "DAC con entrada óptica y jack", "tv-bal": "DAC óptico con 4,4 mm", "tv-pas": "DAC óptico + amplificador", "tv-act": "DAC con entrada óptica",
              "tt-hp": "Previo de phono con jack", "tt-bal": "Previo de phono + ampli de auriculares", "tt-pas": "Previo de phono + amplificador", "tt-act": "Previo de phono",
              "line-hp": "Ampli de auriculares", "line-bal": "Ampli de auriculares de 4,4 mm", "line-pas": "Solo un amplificador", "line-act": "Solo un cable"}),
    "en": dict(
        title="Audio Setup Builder: Which DAC or Amp Do You Need to Connect Your Gear?",
        h1="🔌 What do I need to connect my audio gear?",
        meta="Pick where the sound comes from, what you want to connect and your budget. See which DAC or amplifier you need, which cables, and how much the devices cost.",
        lead="Choose your source, output and budget to see the devices and cables you need. Prices exclude cables, shipping and taxes.",
        q=["1. Where does the sound come from?", "2. What do you want to connect?", "3. Budget for devices only"],
        src=["💻 PC or laptop", "📱 Phone, wired", "📶 Phone, Bluetooth", "📺 TV", "💿 Turntable", "🎚️ RCA or AUX output"],
        dst=["🎧 Wired headphones", "🎧 Balanced headphones (4.4 mm)", "🔈 Passive speakers", "🔊 Powered speakers or an amp with RCA"],
        psu=". Price with {v} power supply",
        any="No limit", tier=["Cheapest", "Middle", "Most expensive in your budget", "High end"], see="See result", from_="from", one="Recommended option",
        total="Devices only", buy="See current price", cables="Cables you need",
        cab=dict(usb="USB cable", usbc="USB-C cable (an adapter for a Lightning iPhone)", bt="none: Bluetooth", opt="optical cable (Toslink)", rca="RCA cable", rcag="RCA cable plus the turntable's ground wire",
                 aux="3.5 mm to RCA cable", line="RCA or AUX cable, depending on your output", spk="speaker wire", hp="", bal=""),
        short=dict(usb="USB", usbc="USB-C", bt="Bluetooth", opt="optical", rca="RCA", rcag="RCA + ground", aux="3.5 mm–RCA", line="RCA or AUX", spk="speaker wire", hp="jack", bal="4.4 mm"),
        notes=dict(tv="Your TV needs an optical output. In its sound settings, choose stereo PCM.",
                   tt="For MM cartridges, the most common type. If your turntable has a built-in preamp (PHONO/LINE switch), pick “RCA or AUX output”.",
                   pas="Amplifier prices include the power supply: in the store, pick that option and your country's plug, because the preselected one usually comes without it. Also check your speakers' impedance.",
                   act="Check that your powered speakers have an RCA or AUX input. If they have USB or Bluetooth, you may need nothing.",
                   phone="A desktop unit can draw more current than a phone supplies: use its own power supply if it has one.",
                   hp="If your headphone plug is 6.35 mm and the output is 3.5 mm (or the other way round), you need an adapter.",
                   bal="You need headphones with a 4.4 mm balanced cable.",
                   su1="The SMSL SU-1 has no volume control: if the TV remote doesn't change the optical output (usual), set the volume on the speakers."),
        none="No combination from our list fits that budget. The cheapest one is {p}.",
        nothing="You don't need to buy a box: an RCA cable, or 3.5 mm to RCA, is enough, depending on your connectors.",
        copy="🔗 Copy link", copied="Copied ✓", img="🖼️ Download image", share="📤 Share",
        note="Prices checked {d}, not counting cables or possible tax and shipping; they can change. Connections are from maker and store spec pages; we have not tested these combinations. Links are affiliate links: if you buy, we earn a small commission at no cost to you.",
        req=dict(h="📝 Rather ask in a forum or on Discord?", p="Fill in what you know and copy a tidy question. The text has no links and no ads.",
                 f=[["country", "Country", "e.g. Germany"], ["have", "Gear you already own", "brand and model"], ["use", "Main use", "music, games, movies…"]],
                 cond="New or used", co=["Either is fine", "New only", "Used is fine too"], copy="📋 Copy the question", ed="Question text (you can edit it)",
                 t="Looking for advice on an audio setup", l=["Country", "Budget", "Source", "Connecting", "Already own", "Main use", "New or used"], q="Question: what do I need between the two, and what would you buy?", fill="(fill in)"),
        tab_h="Every combination at a glance", tab_from="From", guide="Guide: DACs and amps by budget →",
        img_note="Approximate prices, {d}. Cables not included.", strip="🔌 What do you need to connect your gear? Build it in 10 seconds →",
        cell=dict(hp="DAC with a headphone output", bal="DAC with a 4.4 mm output", pas="DAC + amplifier", act="DAC with RCA out"),
        over={"bt-hp": "Bluetooth receiver with a jack", "bt-bal": "Bluetooth receiver with 4.4 mm", "bt-pas": "Amplifier with Bluetooth", "bt-act": "DAC with Bluetooth",
              "tv-hp": "DAC with optical in and a jack", "tv-bal": "Optical DAC with 4.4 mm", "tv-pas": "Optical DAC + amplifier", "tv-act": "DAC with optical in",
              "tt-hp": "Phono preamp with a jack", "tt-bal": "Phono preamp + headphone amp", "tt-pas": "Phono preamp + amplifier", "tt-act": "Phono preamp",
              "line-hp": "Headphone amp", "line-bal": "Headphone amp with 4.4 mm", "line-pas": "Just an amplifier", "line-act": "Just a cable"}),
}


def _cables(s: str, d: str, ids: list) -> list:
    """Cable keys: source -> box (-> box) -> target. Nobsound amps take a 3.5 mm AUX plug instead of RCA."""
    first = {"pc": "usb", "phone": "usbc", "bt": "bt", "tv": "opt", "tt": "rcag", "line": "line"}[s]
    mid = ["aux" if b in (NS10, NS01) else "rca" for b in ids[1:]]
    return [first] + mid + [{"hp": "hp", "bal": "bal", "pas": "spk", "act": "rca"}[d]]


def data(lang: str, settings: dict) -> dict:
    from engine.core import LANGS
    ok, rate, k = CG._ok(settings), LANGS[lang]["currency_rate_from_usd"], 1 if lang == "es" else 2
    base = settings.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    ps = {i: dict(n=v[0], w=(HE[i] if lang == "he" else v[k]) + (T[lang]["psu"].format(v=ok[i]["psu_shown"]) if ok[i].get("psu_shown") else ""), p=round(ok[i]["price_usd"] * rate, 2), g=ok[i]["img"], u=base + "?ulp=" + urllib.parse.quote(
        f"https://www.aliexpress.com/item/{i}.html", safe="") + f"&subid={lang}_guide_setup") for i, v in INFO.items() if i in ok and ok[i].get("price_usd")}
    ch = {f"{s}-{d}": [dict(i=c, c=_cables(s, d, c)) for c in v if all(i in ps for i in c)] for (s, d), v in CHAINS.items()}
    ck = min((ok[i]["checked"] for i in ps if ok[i].get("checked")), default="")
    return dict(p=ps, ch=ch, cur=LANGS[lang]["currency"], d=".".join(reversed(ck.split("-"))), src=SRC, dst=DST, b=BUDGETS[lang], t=T[lang], lang=lang,
                url=f"https://dealim.net/{lang}/{PATH}")


def ready(settings: dict) -> bool:
    d = data("en", settings)
    return sum(1 for k, v in d["ch"].items() if v) >= 18


def strip(lang: str, slot: str) -> str:
    return (f'<a href="/{lang}/{PATH}.html?slot={slot}" style="display:block;margin:16px 0;padding:14px 18px;border-radius:14px;'
            f'background:linear-gradient(90deg,#0d1b2a,#1b998b);color:#fff;font-weight:700;text-decoration:none">{html.escape(T[lang]["strip"])}</a>')


FOLLOW = {
    "he": ("🔔 מחכים שהמחיר ירד?", "הבוט ישלח לכם הודעה בטלגרם כשנפרסם דיל על DAC, מגבר, אוזניות או רמקולים. חינם, ומפסיקים עם ‎/stop.",
           "עדכנו אותי בדילים של אודיו", "או הצטרפו לערוץ עם כל הדילים"),
    "es": ("🔔 ¿Esperas a que baje de precio?", "El bot te escribe por Telegram cuando publiquemos una oferta de DAC, amplificadores, auriculares o altavoces. Gratis, y se quita con /stop.",
           "Avisarme de ofertas de audio", "O sigue el canal con todas las ofertas"),
    "en": ("🔔 Waiting for a better price?", "The bot messages you on Telegram when we post a deal on DACs, amps, headphones or speakers. Free, and /stop turns it off.",
           "Alert me about audio deals", "Or follow the channel with every deal"),
}


def _follow(lang: str) -> str:
    """Follow box for audio visitors (26.12): the generic channel offer does not speak to them. Deep link handled in engine/groups.py private()."""
    from webgen.build import SETTINGS, tg_url
    e, (h, txt, cta, ch) = html.escape, FOLLOW[lang]
    return (f'<section class="box follow" id="follow"><h3>{e(h)}</h3><p>{e(txt)}</p>'
            f'<a class="see" style="display:inline-block;text-align:center;text-decoration:none" href="https://t.me/{SETTINGS["bot_username"]}?start=audio_{lang}" rel="noopener">{e(cta)}</a>'
            f'<p style="margin:10px 0 0"><a href="{tg_url(lang)}" rel="noopener">✈ {e(ch)}</a></p></section>')


def body(lang: str, settings: dict) -> str:
    e, t, D = html.escape, T[lang], data(lang, settings)
    btn = lambda g, v, x: f'<button type="button" data-g="{g}" data-v="{v}" aria-pressed="false">{e(x)}</button>'
    cur = D["cur"]
    rows = "".join(f"<tr><th>{e(t['src'][a])}</th>" + "".join(f'<td><a href="?de={s}&amp;a={d}">{e(t["over"].get(f"{s}-{d}") or t["cell"][d])}</a></td>' for d in DST) + "</tr>" for a, s in enumerate(SRC))
    return (CSS + f'<section class="hero" style="background:linear-gradient(135deg,#0d1b2a,#1b998b);color:#fff;padding:22px 20px;border-radius:14px;margin:14px 0"><h1>{e(t["h1"])}</h1><p style="color:inherit;opacity:.95">{e(t["lead"])}</p></section>'
            f'<section class="box su" id="su"><h2>{e(t["q"][0])}</h2><div class="opt">{"".join(btn("s", s, x) for s, x in zip(SRC, t["src"]))}</div>'
            f'<h2>{e(t["q"][1])}</h2><div class="opt">{"".join(btn("d", s, x) for s, x in zip(DST, t["dst"]))}</div>'
            f'<h2>{e(t["q"][2])}</h2><div class="opt">{btn("b", 0, t["any"])}{"".join(btn("b", v, f"{v} €" if lang == "es" else cur + str(v)) for v in BUDGETS[lang])}</div>'
            f'<button type="button" id="see" class="see" aria-controls="out"></button></section>'
            f'<div id="out" aria-live="polite"></div>'
            + _follow(lang) +
            f'<p class="note">{e(t["note"].format(d=D["d"]))}</p>'
            + _request(t["req"]) +
            f'<h2>{e(t["tab_h"])}</h2><div style="overflow-x:auto"><table class="sut"><thead><tr><th>{e(t["tab_from"])}</th>{"".join(f"<th>{e(x)}</th>" for x in t["dst"])}</tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p style="text-align:center;font-weight:700"><a href="{"/he/niche/audio.html" if lang == "he" else f"/{lang}/guide/{CG.SLUG}.html"}?slot=setup">{e(t["guide"])}</a></p>'
            '<script id="sud" type="application/json">' + json.dumps(D, ensure_ascii=False).replace("</", "<\\/") + "</script>" + JS)


def _request(r: dict) -> str:
    """'Ask in a forum' box: a clean, link-free question built from the visitor's choices (25.12.2026)."""
    e = html.escape
    f = "".join(f'<label>{e(n)}<input data-r="{k}" type="text" maxlength="80" placeholder="{e(ph)}" autocomplete="off"></label>' for k, n, ph in r["f"])
    return (f'<details class="box rq" id="rq"><summary><h2>{e(r["h"])}</h2></summary><p>{e(r["p"])}</p><div class="rqf">{f}'
            f'<label>{e(r["cond"])}<select data-r="cond">{"".join(f"<option>{e(x)}</option>" for x in r["co"])}</select></label></div>'
            f'<label>{e(r["ed"])}<textarea id="rqt" rows="10"></textarea></label><div class="sact"><button type="button" id="rqc">{e(r["copy"])}</button></div></details>')


def schema(lang: str) -> dict:
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": T[lang]["title"], "description": T[lang]["meta"], "inLanguage": lang,
            "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "url": f"https://dealim.net/{lang}/{PATH}",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}


CSS = """<style>.su h2{font-size:1.05rem;margin:14px 0 8px}.su h2:first-child{margin-top:0}.opt{display:flex;flex-wrap:wrap;gap:8px}
.opt button,.sact button{font:inherit;cursor:pointer;padding:10px 14px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:inherit;text-align:start}
.opt button[aria-pressed=true]{background:#1b7f74;border-color:#1b7f74;color:#fff;font-weight:600}
.opt button:focus-visible,.sact button:focus-visible{outline:3px solid #ff6a00;outline-offset:2px}
.rq summary{cursor:pointer}.rq summary h2{display:inline;font-size:1.1rem}.rqf{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:10px;margin:10px 0}
.rq label{display:block;font-size:.9rem}.rq input,.rq select,.rq textarea{display:block;width:100%;box-sizing:border-box;margin-top:4px;padding:9px;border:1px solid var(--line);border-radius:10px;font:inherit;background:var(--card);color:inherit}
.see{display:none}@media(max-width:760px){.see{display:block;width:100%;margin-top:16px;padding:13px;border:0;border-radius:999px;background:#cf4a00;color:#fff;font:inherit;font-weight:800;cursor:pointer;box-shadow:0 6px 18px rgba(0,0,0,.25)}}
.chain{margin:14px 0}.chain h3{margin:0 0 10px}.flow{display:flex;align-items:stretch;gap:6px;flex-wrap:wrap}.end{align-self:center;font-weight:600;max-width:150px}
.cab{align-self:center;font-size:.8rem;opacity:.8;text-align:center;min-width:56px}.cab b{display:block;font-size:1.2rem;line-height:1}
.bx{flex:1 1 210px;max-width:330px;border:1px solid var(--line);border-radius:12px;padding:10px;display:flex;gap:10px}.bx img{width:76px;height:76px;object-fit:cover;border-radius:8px;flex:none}
.bx small{display:block;margin:3px 0 6px}.bx a{font-weight:700;text-decoration:underline}.tot{font-size:1.15rem;margin:12px 0 4px}.sact{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.sut{border-collapse:collapse;font-size:.88rem;min-width:640px;width:100%}.sut th,.sut td{padding:8px 6px;border-bottom:1px solid var(--line);text-align:start;vertical-align:top}.sut a{text-decoration:underline}
@media(max-width:640px){.flow{flex-direction:column}.end{max-width:none;align-self:flex-start}.cab{align-self:flex-start;display:flex;gap:6px;align-items:center;padding-inline-start:12px}.cab b{transform:rotate(90deg)}[dir=rtl] .cab b{transform:rotate(-90deg)}.bx{max-width:none;flex:none}}</style>"""

JS = r"""<script>(function(){var D=JSON.parse(document.getElementById('sud').textContent),T=D.t,out=document.getElementById('out'),q=new URLSearchParams(location.search);
var S={s:D.src.indexOf(q.get('de'))>-1?q.get('de'):'pc',d:D.dst.indexOf(q.get('a'))>-1?q.get('a'):'pas',b:D.b.indexOf(+q.get('p'))>-1?+q.get('p'):0};
function el(t,x,c){var e=document.createElement(t);if(x!=null)e.textContent=x;if(c)e.className=c;return e}
function m(v){return D.lang==='es'?v.toFixed(2).replace('.',',')+'\u00a0€':D.cur+v.toFixed(2)}function sum(c){return c.i.reduce(function(a,i){return a+D.p[i].p},0)}
function lab(a,k,v){return a[k.indexOf(v)]}function plain(s){return s.replace(/^[^\p{L}\p{N}¿]+/u,'')}
function link(){return D.url+'?de='+S.s+'&a='+S.d+(S.b?'&p='+S.b:'')+'&ref=setup_share'}
function pick(){var all=(D.ch[S.s+'-'+S.d]||[]).slice().sort(function(a,b){return sum(a)-sum(b)}),f=all.filter(function(c){return !S.b||sum(c)<=S.b});
var r=f.length<4?f:[f[0],f[Math.floor((f.length-1)/2)],f[f.length-1]];return {all:all,r:r}}
function cab(k){var d=el('div',null,'cab');d.appendChild(el('b',D.lang==='he'?'←':'→'));d.appendChild(document.createTextNode(T.short[k]));return d}
function copy(btn){function ok(){var o=btn.dataset.o||(btn.dataset.o=btn.textContent);btn.textContent=T.copied;setTimeout(function(){btn.textContent=o},1500)}
if(navigator.clipboard)navigator.clipboard.writeText(link()).then(ok,function(){prompt('',link())});else prompt('',link())}
function wrap(g,t,x,y,w,h,max){var a=t.split(' '),l='',n=0;for(var i=0;i<a.length;i++){var z=l?l+' '+a[i]:a[i];if(g.measureText(z).width>w&&l){g.fillText(l,x,y);y+=h;l=a[i];if(++n>=max-1){l=a.slice(i).join(' ');while(g.measureText(l+'…').width>w&&l.length>3)l=l.slice(0,-1);if(l!==a.slice(i).join(' '))l+='…';break}}else l=z}g.fillText(l,x,y);return y+h}
function draw(c,og){var W=1200,H=630,cv=document.createElement('canvas');cv.width=W;cv.height=H;var g=cv.getContext('2d'),F='Rubik,Arial,sans-serif';
var bg=g.createLinearGradient(0,0,W,H);bg.addColorStop(0,'#0d1b2a');bg.addColorStop(1,'#14766b');g.fillStyle=bg;g.fillRect(0,0,W,H);
var from=plain(lab(T.src,D.src,S.s)),to=plain(lab(T.dst,D.dst,S.d));g.fillStyle='#fff';g.font='800 42px '+F;wrap(g,from+' → '+to,50,84,W-100,48,2);
var nodes=[{t:from}].concat(c.i.map(function(i){return D.p[i]}),[{t:to}]),n=nodes.length,gap=n>3?104:130,w=(W-100-gap*(n-1))/n,y=186,h=258;
nodes.forEach(function(o,i){var x=50+i*(w+gap);g.fillStyle=o.n?'#fff':'rgba(255,255,255,.14)';g.beginPath();if(g.roundRect)g.roundRect(x,y,w,h,18);else g.rect(x,y,w,h);g.fill();
g.fillStyle=o.n?'#0d1b2a':'#fff';g.font='800 '+(n>3?23:27)+'px '+F;var yy=wrap(g,o.n||o.t,x+16,y+42,w-32,30,3);
if(o.n){g.font='400 '+(n>3?16:18)+'px '+F;g.fillStyle='#41525f';wrap(g,o.w,x+16,yy+2,w-32,22,5);g.font='800 26px '+F;g.fillStyle='#14766b';if(!og)g.fillText(m(o.p),x+16,y+h-18)}
if(i<n-1){var cx=x+w+gap/2;g.fillStyle='#ffb066';g.textAlign='center';g.font='800 40px '+F;g.fillText('→',cx,y+h/2+6);g.font='600 15px '+F;g.fillStyle='#fff';T.short[c.c[i]].split(' ').reduce(function(yy,s){g.fillText(s,cx,yy);return yy+18},y+h/2+32);g.textAlign='left'}});
g.fillStyle='#fff';g.font='800 36px '+F;g.fillText(og?plain(T.h1):T.total+': '+m(sum(c)),50,490);g.font='400 20px '+F;g.globalAlpha=.85;g.fillText(og?T.lead:T.img_note.replace('{d}',D.d),50,526);g.globalAlpha=1;
g.fillStyle='#ffb066';g.font='800 28px '+F;g.fillText(D.url.replace('https://',''),50,590);return cv}
window.__setupDraw=function(i,og){return draw(pick().r[i||0],og)};
function image(c,share){var go=function(){draw(c).toBlob(function(b){var f=new File([b],'audio-setup.png',{type:'image/png'});
if(share&&navigator.canShare&&navigator.canShare({files:[f]})){navigator.share({files:[f],url:link()}).catch(function(){});return}
var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='audio-setup-'+S.s+'-'+S.d+'.png';document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},4000)},'image/png')};
if(document.fonts&&document.fonts.load)Promise.all([document.fonts.load('800 20px Rubik'),document.fonts.load('400 20px Rubik')]).then(go,go);else go()}
var R=document.getElementById('rq'),RT=document.getElementById('rqt'),edited=false;
function ask(){if(edited)return;var q=T.req,v={};R.querySelectorAll('[data-r]').forEach(function(x){v[x.dataset.r]=x.value.trim()});
var a=[v.country,S.b?(D.lang==='es'?S.b+' €':D.cur+S.b):T.any,plain(lab(T.src,D.src,S.s)),plain(lab(T.dst,D.dst,S.d)),v.have,v.use,v.cond];
RT.value=q.t+'\n\n'+q.l.map(function(n,i){return n+': '+(a[i]||q.fill)}).join('\n')+'\n\n'+q.q}
R.addEventListener('input',function(e){if(e.target===RT)edited=true;else ask()});
document.getElementById('rqc').onclick=function(){var b=this;function ok(){var o=b.dataset.o||(b.dataset.o=b.textContent);b.textContent=T.copied;setTimeout(function(){b.textContent=o},1500)}
function old(){RT.focus();RT.select();try{if(document.execCommand('copy'))ok()}catch(e){}}if(navigator.clipboard)navigator.clipboard.writeText(RT.value).then(ok,old);else old()};
function render(){document.querySelectorAll('#su button[data-g]').forEach(function(b){b.setAttribute('aria-pressed',String(S[b.dataset.g])===b.dataset.v)});out.textContent='';
var P=pick(),notes=[T.notes[S.s],T.notes[S.d],S.d==='act'&&P.r.some(function(c){return c.i.length===1&&D.p[c.i[0]].n==='SMSL SU-1'})&&S.s==='tv'?T.notes.su1:''].filter(Boolean),see=document.getElementById('see');
see.textContent=P.r.length?T.see+': '+T.from_+' '+m(sum(P.r[0]))+' ↓':T.see+' ↓';
if(!P.all.length){var bx=el('section',null,'box');bx.appendChild(el('p',T.nothing));out.appendChild(bx)}
else if(!P.r.length){var bn=el('section',null,'box');bn.appendChild(el('p',T.none.replace('{p}',m(sum(P.all[0])))));out.appendChild(bn)}
P.r.forEach(function(c,k){var s=el('section',null,'box chain'),n=P.r.length;s.appendChild(el('h3',n===1?T.one:k===0?T.tier[0]:k===n-1?T.tier[S.b?2:3]:T.tier[1]));
var f=el('div',null,'flow');f.appendChild(el('div',lab(T.src,D.src,S.s),'end'));
c.i.forEach(function(i,j){var p=D.p[i];f.appendChild(cab(c.c[j]));var b=el('div',null,'bx'),im=new Image();im.src=p.g;im.alt=p.n;im.loading='lazy';im.referrerPolicy='no-referrer';b.appendChild(im);
var x=el('div');x.appendChild(el('b',p.n));x.appendChild(el('small',p.w));x.appendChild(el('span',m(p.p)+' · '));var a=el('a',T.buy);a.href=p.u;a.rel='sponsored nofollow';a.target='_blank';x.appendChild(a);b.appendChild(x);f.appendChild(b)});
f.appendChild(cab(c.c[c.c.length-1]));f.appendChild(el('div',lab(T.dst,D.dst,S.d),'end'));s.appendChild(f);
s.appendChild(el('p',T.total+': '+m(sum(c)),'tot')).style.fontWeight='700';
var cs=c.c.map(function(x){return T.cab[x]}).filter(Boolean);if(cs.length)s.appendChild(el('p',T.cables+': '+cs.filter(function(x,i){return cs.indexOf(x)===i}).join('; ')+'.'));
var act=el('div',null,'sact'),b1=el('button',T.copy),b2=el('button',T.img);b1.type=b2.type='button';b1.onclick=function(){copy(b1)};b2.onclick=function(){image(c)};act.appendChild(b1);if(T.img)act.appendChild(b2);
if(T.share&&navigator.canShare){var b3=el('button',T.share);b3.type='button';b3.onclick=function(){image(c,true)};act.appendChild(b3)}s.appendChild(act);out.appendChild(s)});
if(notes.length){var u=el('ul');notes.forEach(function(x){u.appendChild(el('li',x))});out.appendChild(u)}ask()}
document.getElementById('see').addEventListener('click',function(){out.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'})});
document.getElementById('su').addEventListener('click',function(e){var b=e.target.closest('button[data-g]');if(!b)return;S[b.dataset.g]=b.dataset.g==='b'?+b.dataset.v:b.dataset.v;
var z=new URLSearchParams(location.search);z.set('de',S.s);z.set('a',S.d);if(S.b)z.set('p',S.b);else z.delete('p');try{history.replaceState(null,'','?'+z)}catch(x){}render()});render()})()</script>"""
