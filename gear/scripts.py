"""Video scripts, English and Spanish. A scene = kind + screen text + spoken sentences.
kinds: title, text (big line + small lines), pic (drawing from gear.draw), test (speech over background), pick (the four answers), end (QR code)."""

LONG = {
 "dialogue": {
  "en": {"title": "Can't hear dialogue on TV? Test one setting from your sofa", "scenes": [
    {"kind": "title", "big": "Can't hear dialogue on TV?", "say": ["Can't hear dialogue on TV? Let's test one setting, without leaving the sofa."]},
    {"kind": "text", "big": "Set a comfortable volume.\nThen leave it alone.", "small": ["Only one programme? Its mix is the cause.", "All of them? Keep watching."], "say": ["Set a comfortable volume, and leave it there.", "First question: is it one programme, or all of them?", "If it is only one, the mix of that programme is the cause."]},
    {"kind": "test", "big": "Test 1", "small": ["How many details do you catch?"], "say": ["Listen to this sentence."], "test": "The train to the coast leaves at seven, from the platform behind the old market.", "seed": 1},
    {"kind": "text", "big": "Turn on speech mode", "small": ["TV, soundbar or receiver > Sound menu", "Clear Voice / Dialogue / Speech / Voice", "Pause the video while you look for it"], "undo": "To undo: turn the same setting off", "menu": ["Sound", "Bass boost", "Surround", "Speech mode"], "say": ["Now open the sound menu of your TV, soundbar or receiver, and turn on speech mode.", "It may be called Clear Voice, Dialogue, or Speech.", "Pause the video while you look for it. To undo it later, just turn it off."]},
    {"kind": "test", "big": "Test 2", "small": ["Same volume, same kind of background"], "say": ["Same volume. Here is a new sentence."], "test": "My sister left the keys with the neighbour, in the blue house near the bridge.", "seed": 2},
    {"kind": "pick", "big": "How was it?", "opts": ["Better", "No change", "Worse", "Not tried yet"], "say": ["Was it better, the same, or worse? Or have you not tried it yet?", "If it did not help, turn it off, and try the next step: change the TV's sound output from Auto to P C M."]},
    {"kind": "text", "big": "Now try your own programme", "small": ["A rough comparison, not a hearing test.", "It does not measure your room.", "It cannot check a separate centre speaker."], "say": ["Now go back to your own programme and compare again. That is the result that counts.", "This is a rough comparison. It does not test your hearing, or measure your room."]},
    {"kind": "end", "big": "All seven steps,\nand how to undo each one", "say": ["Scan the code for all seven steps, and how to undo each one. It is free, and there is no sign-up."]}]},
  "es": {"title": "¿No entiendes los diálogos de la tele? Prueba un ajuste desde el sofá", "scenes": [
    {"kind": "title", "big": "¿No entiendes los diálogos de la tele?", "say": ["¿No entiendes los diálogos de la tele? Vamos a probar un ajuste, sin levantarte del sofá."]},
    {"kind": "text", "big": "Pon un volumen cómodo.\nY ya no lo toques.", "small": ["¿Solo un programa? La causa es su mezcla.", "¿Todos? Sigue mirando."], "say": ["Pon un volumen cómodo, y ya no lo toques.", "Primera pregunta: ¿te pasa con un programa, o con todos?", "Si es solo con uno, la causa es la mezcla de ese programa."]},
    {"kind": "test", "big": "Prueba 1", "small": ["¿Cuántos detalles entiendes?"], "say": ["Escucha esta frase."], "test": "El tren de la costa sale a las siete, desde el andén que está detrás del mercado viejo.", "seed": 1},
    {"kind": "text", "big": "Activa el modo de voz", "small": ["Tele, barra o receptor > menú de sonido", "Clear Voice / Diálogo / Voz", "Pausa el vídeo mientras lo buscas"], "undo": "Para deshacerlo: desactiva el mismo ajuste", "menu": ["Sonido", "Refuerzo de graves", "Envolvente", "Modo de voz"], "say": ["Ahora abre el menú de sonido de la tele, de la barra o del receptor, y activa el modo de voz.", "Puede llamarse Diálogo, Voz clara, o Voz.", "Pausa el vídeo mientras lo buscas. Para deshacerlo, basta con desactivarlo."]},
    {"kind": "test", "big": "Prueba 2", "small": ["Mismo volumen, mismo tipo de fondo"], "say": ["Mismo volumen. Aquí va otra frase."], "test": "Mi hermana dejó las llaves a la vecina, en la casa azul que está cerca del puente.", "seed": 2},
    {"kind": "pick", "big": "¿Qué tal?", "opts": ["Mejor", "Igual", "Peor", "Aún no lo he probado"], "say": ["¿Ha ido mejor, igual, o peor? ¿O aún no lo has probado?", "Si no ha ayudado, desactívalo y prueba lo siguiente: cambia la salida de sonido de la tele, de Auto a pe ce eme."], "cap": {"pe ce eme": "PCM"}},
    {"kind": "text", "big": "Ahora, con tu programa", "small": ["Es una comparación aproximada, no una prueba de oído.", "No mide tu salón.", "No comprueba un altavoz central aparte."], "say": ["Ahora vuelve a tu programa y compara otra vez. Ese es el resultado que cuenta.", "Es una comparación aproximada. No examina tu oído, ni mide tu salón."]},
    {"kind": "end", "big": "Los siete pasos,\ny cómo deshacer cada uno", "say": ["Escanea el código para ver los siete pasos, y cómo deshacer cada uno. Es gratis, y sin registro."]}]}}}

SHORT = {
 "sofa51": {
  "en": {"title": "5.1 with the sofa against the wall?", "scenes": [
    {"kind": "title", "big": "5.1 with the sofa against the wall?", "say": ["Can you use five point one with the sofa against the wall? Yes."]},
    {"kind": "pic", "pic": 0, "big": "Surrounds at your sides", "say": ["In five point one, the surround speakers go at your sides, not behind you.", "Put them slightly forward, and a little above ear height."]},
    {"kind": "text", "big": "7.1? No.", "small": ["It needs speakers behind you."], "say": ["Seven point one needs speakers behind you, so skip it."]},
    {"kind": "pic", "pic": 1, "big": "One side open? Try 3.1", "say": ["Only one usable side? A good three point one beats a badly placed five point one."]},
    {"kind": "end", "big": "Plan your room", "say": ["Try it with your own room and budget."]}]},
  "es": {"title": "¿5.1 con el sofá contra la pared?", "scenes": [
    {"kind": "title", "big": "¿5.1 con el sofá contra la pared?", "say": ["¿Cabe un cinco punto uno con el sofá contra la pared? Sí."]},
    {"kind": "pic", "pic": 0, "big": "Envolventes a los lados", "say": ["En un cinco punto uno, los envolventes van a los lados, no detrás.", "Ponlos algo adelantados, y un poco por encima del oído."]},
    {"kind": "text", "big": "¿7.1? No.", "small": ["Necesita altavoces detrás de ti."], "say": ["El siete punto uno necesita altavoces detrás de ti, así que descártalo."]},
    {"kind": "pic", "pic": 1, "big": "¿Un lado abierto? 3.1", "say": ["¿Solo sirve un lado? Un buen tres punto uno vale más que un cinco punto uno mal colocado."]},
    {"kind": "end", "big": "Planea tu salón", "say": ["Pruébalo con tu salón y tu presupuesto."]}]}},
 "boomy": {
  "en": {"title": "Boomy bass? Try this for free", "scenes": [
    {"kind": "title", "big": "Bass sounds boomy?", "say": ["Does your bass sound boomy? Don't buy anything yet."]},
    {"kind": "text", "big": "Lean 40 cm forward", "small": ["Same song. Less boom?", "Then your seat is the problem."], "say": ["Play a song with steady bass, and lean forty centimetres forward.", "Less boom? Then your seat is in a bass peak."]},
    {"kind": "pic", "pic": 0, "big": "Corner = more bass", "say": ["Corners and walls make some notes much stronger."]},
    {"kind": "pic", "pic": 1, "big": "Move one thing", "say": ["Move the subwoofer half a metre out of the corner. Play the same song, and compare."]},
    {"kind": "end", "big": "Five free tests", "say": ["Five free tests, one at a time."]}]},
  "es": {"title": "¿Retumban los graves? Prueba esto gratis", "scenes": [
    {"kind": "title", "big": "¿Te retumban los graves?", "say": ["¿Te retumban los graves? No compres nada todavía."]},
    {"kind": "text", "big": "Inclínate 40 cm hacia delante", "small": ["La misma canción. ¿Retumba menos?", "Entonces es tu asiento."], "say": ["Pon una canción con un bajo constante, e inclínate cuarenta centímetros hacia delante.", "¿Retumba menos? Entonces tu asiento está en un pico de graves."]},
    {"kind": "pic", "pic": 0, "big": "Esquina = más graves", "say": ["Las esquinas y las paredes refuerzan mucho algunas notas."]},
    {"kind": "pic", "pic": 1, "big": "Mueve una sola cosa", "say": ["Saca el subwoofer medio metro de la esquina. Pon la misma canción, y compara."]},
    {"kind": "end", "big": "Cinco pruebas gratis", "say": ["Cinco pruebas gratis, de una en una."]}]}}}
