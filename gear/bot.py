"""Answer to /audio in Telegram: a short useful answer to one question, or the list of questions. Only when a person asks."""
import re
from urllib.parse import quote

from gear.topics import TOPICS

BASE = "https://dealim.net"
KEYS = {"dialogue": r"dialog|di[aá]log|speech|voice|voces|voz|hear|entiendo|דיבור|דיאלוג", "sofa51": r"5\.1|7\.1|surround|envolv|sofa|sof[aá]|ספה|סראונד",
        "ampmatch": r"\bamp|ampli|impedan|ohm|watt|vatio|מגבר|אוהם", "barstereo": r"soundbar|barra|stereo|est[eé]reo|סאונדבר|סטריאו", "boomy": r"bass|boom|grave|retumb|sub|בס|סאב"}
X = {"en": ("Ask me about sound, for example: /audio dialogue", "Full tool: build, upgrade, check, fix, compare", "Try it", "Share", "First steps"),
     "es": ("Pregúntame sobre sonido, por ejemplo: /audio diálogos", "Herramienta completa: montar, mejorar, comprobar, arreglar y comparar", "Probarlo", "Compartir", "Primeros pasos")}


def answer(arg: str, lang: str):
    """-> (text, inline keyboard). Hebrew users get the English pages: the advisor exists in English and Spanish."""
    lang = lang if lang in X else "en"
    x, a = X[lang], (arg or "").lower()[:200]
    k = next((k for k, r in KEYS.items() if re.search(r, a)), None)
    if not k:
        rows = [[{"text": v[lang]["h1"], "url": f"{BASE}/{lang}/audio/{v[lang]['slug']}?ref=tg_audio"}] for v in TOPICS.values()]
        return x[0], {"inline_keyboard": rows + [[{"text": x[1], "url": f"{BASE}/{lang}/audio-setup?ref=tg_audio"}]]}
    v = TOPICS[k][lang]
    u = f"{BASE}/{lang}/audio/{v['slug']}"
    steps = "\n".join(f"{i}. {n}" for i, (n, _) in enumerate(v["steps"][:4], 1))
    return (f"{v['h1']}\n\n{v['short']}\n\n{x[4]}:\n{steps}",
            {"inline_keyboard": [[{"text": x[2], "url": u + "?ref=tg_audio"}, {"text": x[3], "url": f"https://t.me/share/url?url={quote(u + '?ref=tg_share')}&text={quote(v['h1'])}"}]]})
