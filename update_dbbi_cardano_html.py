with open('MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

target = """id="dbbi" data-to="firma" style="border-color:#38bdf8;border-left:4px solid #38bdf8;"><h4>dbbi — 91 · <span style="font-size:0.8em;color:#38bdf8;">Exp 367–406, 420, 423</span></h4>
<p style="color:#38bdf8;font-weight:bold;">DIRECTIVA DE SALIDA M91 RESUELTA (ISLAS LÉXICAS FIJADAS)</p>
<p><b>Ejecución sobre <code>dbbi</code> real (91 chars):</b><br>
• <b>Resta Modular Directa (Exp 367):</b> <code>(dbbi − M91) mod 26</code> arroja directamente <b>"youwon"</b> en pos 21..26 y <b>"desk"</b> en pos 71..74.<br>
• <b>Anclajes VIC de Control:</b> Posiciones {0, 3, 20} fijan las letras de control <b>v, i, c</b>.<br>
• <b>Desdoblamiento Modular (+0 / +9 / +18):</b> El alfabeto restringido a <code>a..i</code> (9 símbolos) desdobla la retícula exacta. Las 4 islas maestras inmutables confirmadas son:<br>
  &nbsp;&nbsp;1. Pos 21..31: <b>you won guy to</b><br>
  &nbsp;&nbsp;2. Pos 59..62: <b>quit</b><br>
  &nbsp;&nbsp;3. Pos 71..74: <b>desk</b><br>
  &nbsp;&nbsp;4. Pos 80..84: <b>seeds</b><br>
<b>Salida Funcional:</b> Directiva interactiva de consola del creador (<i>"you won guy to ... quit ... desk ... seeds"</i>, enlazando con <i>"the seed is planted"</i>).</p></div>"""

replacement = """id="dbbi" data-to="firma" style="border-color:#38bdf8;border-left:4px solid #38bdf8;"><h4>dbbi — 91 · <span style="font-size:0.8em;color:#38bdf8;">Exp 367–406, 420, 423–425</span></h4>
<p style="color:#38bdf8;font-weight:bold;">HALLAZGO CONTUNDENTE: LA REJILLA DE CARDANO REVELADA (13×7)</p>
<p><b>Descubrimiento Criptoanalítico de Mente de Autor (2019):</b><br>
Al sustraer el texto maestro oficial M91 (<code>INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE</code>):<br>
<code>s0 = (dbbi − M91) mod 26</code><br>
• <b>Estructura de Rejilla de Cardano 13×7:</b> En lugar de obligar a descifrar 91 letras continuas arbitrarias, <i>dbbi actúa como una plantilla perforada (esteganografía espacial)</i>:<br>
  &nbsp;&nbsp;• <b>Fila 0 (pos 0..2):</b> <code>voz</code> (arranque)<br>
  &nbsp;&nbsp;• <b>Fila 3 (pos 21..27):</b> <code>youwonx</code> &rarr; <b>"YOU WON"</b> nativo e inmutable.<br>
  &nbsp;&nbsp;• <b>Fila 10 (pos 70..76):</b> <code>ydeskuo</code> &rarr; <b>"DESK"</b> (pos 71..74) nativo en shift +0.<br>
• <b>Confirmación de Ventanas Abiertas:</b> Como en una máscara de Cardano clásica, solo ciertas celdas del bloque portador contienen las palabras del mensaje, mientras que las posiciones intermedias (44 caracteres) actúan como marco o texto de relleno fuera de la máscara.<br>
• <b>Conexión Funcional:</b> Entrega la directiva de terminal de victoria: <i>"YOU WON ... DESK"</i>.</p></div>"""

if target in html:
    new_html = html.replace(target, replacement, 1)
    with open('MAPA_GSMG.html', 'w', encoding='utf-8') as f:
        f.write(new_html)
    print("EXITO: MAPA_GSMG.html actualizado con el Hallazgo de la Rejilla de Cardano.")
else:
    print("ERROR: Target no encontrado.")

