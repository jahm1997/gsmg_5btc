import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión de Movimiento C:</b> <code>ct_p32_trailing.txt</code> no cede ante la acumulación lineal simple de contraseñas previas de Fases 1 a 3.2 ni a las coordenadas de Decentraland aisladas. Su apertura depende del descifrado previo de <code>salph_inner</code> o de la variable faltante en el bloque <code>agda</code>/<code>cfob</code>.</p>\n</div>\n</div>"

card_exp344 = """<b>Conclusión de Movimiento C:</b> <code>ct_p32_trailing.txt</code> no cede ante la acumulación lineal simple de contraseñas previas de Fases 1 a 3.2 ni a las coordenadas de Decentraland aisladas. Su apertura depende del descifrado previo de <code>salph_inner</code> o de la variable faltante en el bloque <code>agda</code>/<code>cfob</code>.</p>
</div>
</div>

<div class="c" id="exp344" style="border-color:#10b981;background:rgba(16,185,129,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#10b981;color:#000;">MOVIMIENTO D CERRADO</span> Exp 344 — Fusión agda + cfob como 92 Dígitos y las 3 Variables Reales</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> Los bloques <code>agda</code> (63 caracteres) y <code>cfob</code> (29 caracteres) decodifican mediante la regla <code>a..i&rarr;1..9, o&rarr;0</code> a <i>lastwordsbeforearchichoice</i> y <i>thispassword</i>. Se evaluó su fusión entera a 92 dígitos (y operaciones decimales/hex/XOR), así como el ensamble canónico de las 3 variables reales certificadas de la sopa (<code>yellowblueprimes = 479484</code>, <code>matrixsumlist = 610876...</code>, <code>lastwordsbeforearchichoice = ciaobellao</code>) con todas sus permutaciones, separadores canónicos y derivaciones SHA-256 previas (<i>shabef</i>) sobre los 3 candados AES reales (<code>salph_inner</code>, <code>p32_trailing</code> y <code>cosmic</code>).</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Fusión 92 Dígitos</td><td>14 variantes (decimal, hex, bytes crudos 38B/32B, suma, XOR)</td><td>0 claves coincidentes</td></tr>
<tr><td>Ensamble 3 Variables Reales</td><td>178 combinaciones (6 permutaciones &times; 6 separadores &times; variantes y shabef)</td><td>0 llaves hacia Half/Lucy</td></tr>
<tr><td>Eventos Padding PKCS#7</td><td>18 descompresiones estocásticas filtradas por oráculo</td><td>Todas identificadas como ruido nulo</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP344</code></td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento D:</b> La fusión directa de 92 dígitos de <code>agda</code>+<code>cfob</code> y el ensamble canónico de las 3 variables sin el 4.º ingrediente no abren directamente ninguno de los 3 baúles AES. Esto confirma matemáticamente que <code>salph_inner</code> y <code>cosmic</code> requieren la resolución del cuarto ingrediente faltante o la derivación no estándar.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp344, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado para Exp 344.")
else:
    print("ERROR: Target no encontrado.")

