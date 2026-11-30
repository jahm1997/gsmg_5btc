import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión de Movimiento G:</b> Queda refutada la conjetura de que <code>dbbi</code> represente una clave privada directa en curva elíptica o que su interacción polialfabética lineal con <code>M91</code> abra <code>ct_p32_trailing.txt</code>. La simetría de 91 caracteres es estructural, no una clave directa sin transformar.</p>\n</div>\n</div>"

card_exp348 = """<b>Conclusión de Movimiento G:</b> Queda refutada la conjetura de que <code>dbbi</code> represente una clave privada directa en curva elíptica o que su interacción polialfabética lineal con <code>M91</code> abra <code>ct_p32_trailing.txt</code>. La simetría de 91 caracteres es estructural, no una clave directa sin transformar.</p>
</div>
</div>

<div class="c" id="exp348" style="border-color:#14b8a6;background:rgba(20,184,166,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#14b8a6;color:#000;">MOVIMIENTO H CERRADO</span> Exp 348 — FAED, 'POINT TO YIN' y el 4.º Ingrediente Cósmico</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> El bloque <code>faed</code> (570 caracteres) codifica mediante el tablero straddling (cifrado soviético VIC) frases rectoras verificadas: <i>'POITO YIN' &rarr; 'POINT TO YIN'</i> (tokens 119..127), <i>'KNOWHINT'</i> (tokens 179..186), <i>'FOR HERE EVEN SOVIET'</i> (tokens 218..233) y <i>'FOUTHE' &rarr; 'FOUR THE...'</i> (tokens 404..409). Asimismo, $\pi(570) = 104$ números primos coincide dimensionalmente con los 104 bits de <code>abba1</code>. Se evaluaron los vectores de 104 primos (y filtrados por <code>abba1</code>: <code>sel1</code> de 56 caracteres y <code>sel0</code> de 48 caracteres), así como el ensamble de las 4 partes de la Receta Cósmica (<code>479484</code> + <code>matrixsumlist</code> + <code>ciaobellao</code> + [frases de faed / yinyang]) sobre <code>ct_cosmic.txt</code>, <code>salph_inner</code> y <code>ct_p32_trailing.txt</code>.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Vectores Primos de FAED</td><td>104 primos, sel1 (56 chars), sel0 (48 chars) y concatenaciones</td><td>0 claves concordantes con Half/Lucy</td></tr>
<tr><td>Frases Rectoras de FAED</td><td><i>'pointtoyin'</i>, <i>'knowhint'</i>, <i>'soviet'</i>, <i>'fourthe'</i></td><td>0 textos planos legibles</td></tr>
<tr><td>Ensamble de 4 Ingredientes</td><td>Receta Cósmica con separadores y derivación previa <i>shabef</i></td><td>0 aperturas reales en los 3 candados</td></tr>
<tr><td>Eventos Padding PKCS#7</td><td>35 descompresiones estocásticas auditadas</td><td>Todas identificadas como ruido nulo</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP348</code></td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento H:</b> Las instrucciones reveladas por <code>faed</code> en el cifrado VIC (<i>'POINT TO YIN'</i>) no actúan como contraseñas en texto claro para la Receta Cósmica ni para <code>salph_inner</code>. Su función es un puntero conceptual hacia el Yin (la dualidad de la fase final), ratificando la declaración oficial del autor de que <i>yinyang</i> no se adivina externamente, sino que es el fruto del descifrado de <code>salph_inner</code>.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp348, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado para Exp 348.")
else:
    print("ERROR: Target no encontrado.")

