import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión de Movimiento B:</b> La superposición de las celdas blancas sobre la línea roja no entrega contraseñas directas para los baúles.</p>\n</div>\n</div>"

card_exp343 = """<b>Conclusión de Movimiento B:</b> La superposición de las celdas blancas sobre la línea roja no entrega contraseñas directas para los baúles.</p>
</div>
</div>

<div class="c" id="exp343" style="border-color:#ec4899;background:rgba(236,72,153,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#ec4899;color:#fff;">MOVIMIENTO C CERRADO</span> Exp 343 — Apertura Focalizada de ct_p32_trailing.txt por Ley de Acumulación</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> El candado <code>ct_p32_trailing.txt</code> (80 bytes de CT &rarr; 64 bytes PT = 2 claves privadas SECP256k1 para Half y Lucy) se encuentra físicamente al final del texto descifrado de la Fase 3.2, inmediatamente después de M91. Siguiendo la ley de acumulación observada en Fases 1 a 3, se probaron cadenas acumulativas compuestas por las respuestas de Fase 1, Fase 2, Fase 3, Fase 3.2 (<code>jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple</code>), <code>ciaobellao</code>, coordenadas Decentraland (<code>137,-42</code>), el texto canónico de M91 y constantes del monólogo del Arquitecto (23, 16, 7).</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Cadena Acumulativa</td><td>41 familias de concatenación jerárquica de fases previas</td><td>0 claves concordantes con Half/Lucy</td></tr>
<tr><td>KDF OpenSSL Evaluadas</td><td>EVP <code>sha256</code>, <code>md5</code> y Clave Cruda de 32 bytes</td><td>1 descompresión estocástica de pad=1 (79B ruido a 34.2%, no 64B)</td></tr>
<tr><td>Claves SECP256k1 Extraídas</td><td>Comprobación directa contra <code>1GSMG...</code> y <code>17ucy...</code></td><td>0 pares coincidentes</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP343</code> (64 bytes + pad 16)</td><td><b style="color:#10b981;">100% VERIFICADO Y DETECTADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento C:</b> <code>ct_p32_trailing.txt</code> no cede ante la acumulación lineal simple de contraseñas previas de Fases 1 a 3.2 ni a las coordenadas de Decentraland aisladas. Su apertura depende del descifrado previo de <code>salph_inner</code> o de la variable faltante en el bloque <code>agda</code>/<code>cfob</code>.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp343, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado.")
else:
    print("ERROR: Target no encontrado.")

