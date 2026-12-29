"""Original line drawings (SVG) for the help pages, the share cards and the videos. No third-party artwork."""
import html

INK, ACC, WARN = "#1b1f26", "#14766b", "#cf4a00"


def _t(x, y, s, size=17, c="var(--di,#1b1f26)", a="middle", w=600):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{a}" font-weight="{w}" font-family="Rubik,Arial,sans-serif">{html.escape(s)}</text>'


def room(speakers, sofa=300, wall=True, open_right=False, sub=None, labels=None, note="", w=520, h=380):
    """Top view. speakers: [(x, y, label)], sofa: y of the sofa, sub: (x, y)."""
    d = "var(--di,#1b1f26)"
    right = f'<path d="M{w-20} 20V{h-40}" stroke="{d}" stroke-width="3" {"stroke-dasharray=\'8 10\' opacity=\'.6\'" if open_right else ""}/>'
    o = f'<path d="M{w-20} 20H20V{h-40}H{w-20}" fill="none" stroke="{d}" stroke-width="3"/>{right}'
    o += f'<rect x="{w/2-70}" y="28" width="140" height="10" rx="3" fill="{d}"/>'
    o += f'<rect x="{w/2-90}" y="{sofa}" width="180" height="36" rx="12" fill="{d}" opacity=".18"/><circle cx="{w/2}" cy="{sofa+8}" r="13" fill="{d}"/>'
    for x, y, lab in speakers:
        o += f'<path d="M{x} {y}L{w/2} {sofa+8}" stroke="{ACC}" stroke-width="2" stroke-dasharray="4 7" opacity=".55"/>'
    for x, y, lab in speakers:
        o += f'<circle cx="{x}" cy="{y}" r="15" fill="{ACC}"/>' + (_t(x, y + 6, lab, 15, "#fff") if lab else "")
    if sub:
        o += f'<rect x="{sub[0]-17}" y="{sub[1]-17}" width="34" height="34" rx="5" fill="{WARN}"/>' + _t(sub[0], sub[1] + 5, "SUB", 13, "#fff")
    if note:
        o += _t(w / 2, h - 12, note, 16, w=400)
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(note or "room plan")}">{o}</svg>'


def chain(nodes, vias, bad=None, w=760):
    """Left to right connection: boxes with the cable written on the arrow."""
    n, bw, gap = len(nodes), 0, 120
    bw = (w - gap * (n - 1)) / n
    o = ""
    for i, (a, b) in enumerate(nodes):
        x = i * (bw + gap)
        o += f'<rect x="{x+2}" y="22" width="{bw-4}" height="92" rx="14" fill="var(--dc,#fff)" stroke="var(--di,#1b1f26)" stroke-width="2.5"/>' + _t(x + bw / 2, 64, a, 19) + _t(x + bw / 2, 92, b, 14, w=400)
        if i < n - 1:
            c = WARN if bad == i else ACC
            o += f'<path d="M{x+bw+4} 74H{x+bw+gap-14}" stroke="{c}" stroke-width="5"/><path d="M{x+bw+gap-18} 63l16 11-16 11z" fill="{c}"/>' + _t(x + bw + gap / 2, 58, vias[i], 13)
    return f'<svg viewBox="0 0 {w} 130" role="img" aria-label="{html.escape(" → ".join(a for a, _ in nodes))}">{o}</svg>'


def bars(rows, w=640, unit=" dB", lo=80, hi=112):
    """Horizontal ranges: [(label, from, to, colour)]."""
    o, y = "", 10
    for lab, a, b, c in rows:
        x1, x2 = 10 + (a - lo) / (hi - lo) * (w - 20), 10 + (b - lo) / (hi - lo) * (w - 20)
        x2 = max(x2, x1 + 6)
        o += _t(10, y + 16, lab, 17, a="start") + f'<rect x="10" y="{y+26}" width="{w-20}" height="22" rx="11" fill="var(--di,#1b1f26)" opacity=".1"/><rect x="{x1:.0f}" y="{y+26}" width="{x2-x1:.0f}" height="22" rx="11" fill="{c}"/>'
        o += _t(min(x2 + 8, w - 10) if x2 < w - 130 else x1 - 8, y + 43, (f"{a:g}" if a == b else f"{a:g}–{b:g}") + unit, 16, a="start" if x2 < w - 130 else "end")
        y += 66
    return f'<svg viewBox="0 0 {w} {y}" role="img">{o}</svg>'


def dialogue(before, after, labels, w=640):
    """Voice against background before and after one change (illustration, not a measurement)."""
    o = ""
    for k, (v, b) in enumerate((before, after)):
        x = 40 + k * 310
        o += f'<rect x="{x}" y="{230-v}" width="90" height="{v}" rx="8" fill="{ACC}"/><rect x="{x+110}" y="{230-b}" width="90" height="{b}" rx="8" fill="{WARN}"/>'
        o += _t(x + 45, 252, labels[0], 15) + _t(x + 155, 252, labels[1], 15) + _t(x + 100, 284, labels[2 + k], 19)
    return f'<svg viewBox="0 80 {w} 215" role="img" aria-label="{html.escape(labels[2] + " / " + labels[3])}">{o}</svg>'


def pictures(lang):
    """topic -> list of (svg, caption)."""
    es = lang == "es"
    fr = [(130, 60, "L"), (390, 60, "R")]
    c51 = [(130, 60, "L"), (260, 66, "C"), (390, 60, "R")]
    amp = "Amplificador" if es else "Amplifier"
    return {
        "dialogue": [(dialogue((95, 120), (135, 80), ["voz", "fondo", "antes", "después"] if es else ["voice", "background", "before", "after"]),
                      "Lo que buscas: que la voz quede por encima del fondo, no que suene todo más alto. Ilustración, no una medición." if es else "What you are after: the voice above the background, not everything louder. An illustration, not a measurement.")],
        "sofa51": [(room(c51 + [(50, 285, "SL"), (470, 285, "SR")], 296, sub=(70, 110), note="5.1: envolventes a los lados" if es else "5.1: surrounds at your sides"),
                    "Con el sofá en la pared, los envolventes van a los lados, algo adelantados y por encima del oído." if es else "Sofa on the wall: surrounds at your sides, slightly forward and a little above ear height."),
                   (room(c51, 296, open_right=True, sub=(70, 110), note="3.1: lado derecho abierto" if es else "3.1: right side open"),
                    "Sin sitio a los lados, 3.1 da voces claras y graves con tres altavoces y un sub." if es else "No place at the sides: 3.1 gives clear voices and bass with three speakers and a sub.")],
        "boomy": [(room(fr, 296, sub=(45, 45), note="Antes: esquina y pared" if es else "Before: corner and wall"),
                   "Sub en la esquina y cabeza contra la pared: los dos refuerzan los graves." if es else "Sub in the corner, head against the wall: both add bass."),
                  (room(fr, 240, sub=(200, 60), note="Prueba: sub fuera de la esquina" if es else "Try: sub out of the corner"),
                   "Mueve una sola cosa, vuelve a poner la misma canción y compara." if es else "Move one thing, play the same track again, compare.")],
        "barstereo": [(room([(210, 60, ""), (260, 60, ""), (310, 60, "")], 270, note="Barra: todo sale del centro" if es else "Soundbar: sound from the middle"),
                       "Una barra: una caja, un cable, voces centradas." if es else "Soundbar: one box, one cable, centred voices."),
                      (room([(110, 60, "L"), (410, 60, "R")], 270, note="Estéreo: triángulo de 2 m o más" if es else "Stereo: a triangle, 2 m or wider"),
                       "Estéreo: necesita sitio a ambos lados de la tele y que te sientes hacia el centro." if es else "Stereo: needs space on both sides of the TV and a seat near the middle.")],
        "mains": [(chain([("100–240 V", "50/60 Hz"), ("Cualquier país" if es else "Any country", "adaptador" if es else "plug adapter")], ["sirve" if es else "works"]),
                   "Red universal: solo cambia el enchufe." if es else "Any mains: only the plug changes."),
                  (chain([("120 V", "60 Hz"), ("230 V", "50 Hz")], ["¡no!" if es else "no!"], bad=0),
                   "Solo 120 V en un enchufe de 230 V: se daña, aunque el adaptador encaje." if es else "120 V only in a 230 V socket: damage, even if the adapter fits.")],
        "roomeq": [(chain([("Colocar" if es else "Place", "sub, asiento" if es else "sub, seat"), ("Medir" if es else "Measure", "incluido" if es else "built in"), ("Pagar" if es else "Pay", "solo si falta" if es else "only if needed")], ["1", "2"]),
                    "El orden que menos cuesta: colocar, medir con lo incluido y pagar solo si aún falta." if es else "The cheapest order: place, measure with what you have, pay only if something is still missing.")],
        "opensub": [(room(c51, 296, open_right=True, sub=(55, 60), note="Sub junto a la esquina cerrada" if es else "Sub by the closed corner"),
                     "Lado derecho abierto: el sub empieza en la esquina cerrada y el centro sigue bajo la tele." if es else "Right side open: the sub starts by the closed corner, the centre stays under the TV.")],
        "ampmatch": [(chain([(amp, "4–8 Ω"), ("Altavoces" if es else "Speakers", "86 dB, 6 Ω"), ("Tú" if es else "You", "3 m")], ["cable", "aire" if es else "air"]),
                      "Tres datos deciden: impedancia, sensibilidad y distancia. Los vatios vienen después." if es else "Three facts decide: impedance, sensitivity and distance. Watts come after.")],
    }
