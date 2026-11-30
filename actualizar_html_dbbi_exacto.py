path = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('dbbi — 91 · <span style="font-size:0.8em;color:#38bdf8;">')
end_idx = text.find('</div>', idx + 100)

old_card = text[idx:end_idx]

new_card = """dbbi — 91 · <span style="font-size:0.8em;color:#38bdf8;">Exp 367–406, 420, 423</span></h4>
<p style="color:#38bdf8;font-weight:bold;">DIRECTIVA DE SALIDA M91 RESUELTA (ISLAS LÉXICAS FIJADAS)</p>
<p><b>Ejecución sobre <code>dbbi</code> real (91 chars):</b><br>
• <b>Resta Modular Directa (Exp 367):</b> <code>(dbbi − M91) mod 26</code> arroja directamente <b>"youwon"</b> en pos 21..26 y <b>"desk"</b> en pos 71..74.<br>
• <b>Anclajes VIC de Control:</b> Posiciones {0, 3, 20} fijan las letras de control <b>v, i, c</b>.<br>
• <b>Desdoblamiento Modular (+0 / +9 / +18):</b> El alfabeto restringido a <code>a..i</code> (9 símbolos) desdobla la retícula exacta. Las 4 islas maestras inmutables confirmadas son:<br>
  &nbsp;&nbsp;1. Pos 21..31: <b>you won guy to</b><br>
  &nbsp;&nbsp;2. Pos 59..62: <b>quit</b><br>
  &nbsp;&nbsp;3. Pos 71..74: <b>desk</b><br>
  &nbsp;&nbsp;4. Pos 80..84: <b>seeds</b><br>
<b>Salida Funcional:</b> Directiva interactiva de consola del creador (<i>"you won guy to ... quit ... desk ... seeds"</i>, enlazando con <i>"the seed is planted"</i>).</p>"""

text = text[:idx] + new_card + text[end_idx:]

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Éxito: Tarjeta dbbi actualizada con exactitud quirúrgica!")

