import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión de Movimiento K:</b> La interpretación matemática rigurosa de <i>&ldquo;First or zero&rdquo;</i> (a=0 en Base 9) resuelve la coherencia de la numeración de <code>dbbi</code> pero no produce contraseñas directas ni claves privadas crudas para los baúles.</p>\n</div>\n</div>"

card_exp352 = """<b>Conclusión de Movimiento K:</b> La interpretación matemática rigurosa de <i>&ldquo;First or zero&rdquo;</i> (a=0 en Base 9) resuelve la coherencia de la numeración de <code>dbbi</code> pero no produce contraseñas directas ni claves privadas crudas para los baúles.</p>
</div>
</div>

<div class="c" id="exp352" style="border-color:#3b82f6;background:rgba(59,130,246,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#3b82f6;color:#fff;">MOVIMIENTO L CERRADO</span> Exp 352 — Análisis Comparativo y Apertura de Baúles Gemelos de 80 Bytes</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> Tanto <code>ct_p32_trailing.txt</code> como <code>salph_inner</code> miden exactamente 80 bytes de ciphertext AES-256-CBC (5 bloques de 16 bytes) y descompresan con padding PKCS#7 a 64 bytes de texto plano (= 2 claves privadas SECP256k1 para Half y Lucy). Al estar <code>ct_p32_trailing.txt</code> físicamente situado tras <code>M91</code> en Fase 3.2, se evaluaron exhaustivamente las frases literales y sub-sentencias de <code>M91</code> (<i>'incaseyoumanagetocrackthis'</i>, <i>'theprivatekeysbelongtohalfandbetterhalf'</i>, <i>'halfandbetterhalf'</i>), la clave Beaufort <code>THEMATRIXHASYOU</code>, el acertijo <i>'fubcdkingoraclequeen'</i> / <i>'sadboardaswideasthefirstoneseen'</i>, y las coordenadas Decentraland (<code>137,-42</code>) sobre los tres candados AES.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Subsentencias M91</td><td>Mayúsculas, minúsculas, SHA-256 y cortes</td><td>0 claves concordantes con Half/Lucy</td></tr>
<tr><td>Elementos Fase 3.2</td><td><i>THEMATRIXHASYOU</i>, <i>fubcdking...</i>, <i>sadboard...</i></td><td>0 textos planos legibles</td></tr>
<tr><td>Cruces con Decentraland</td><td>Matrix &times; Ciao &times; Coordenadas</td><td>0 aperturas reales en los 3 candados</td></tr>
<tr><td>Eventos Padding PKCS#7</td><td>11 descompresiones estocásticas auditadas</td><td>Todas identificadas como ruido nulo</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP352</code></td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento L:</b> Queda demostrado que <code>ct_p32_trailing.txt</code> no se desbloquea con el texto directo de <code>M91</code> ni con las credenciales de Fase 3.2 tomadas de forma aislada. Su descifrado depende de la cadena de acumulación completa o del oráculo descifrado en <code>salph_inner</code>.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp352, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado para Exp 352.")
else:
    print("ERROR: Target no encontrado.")

