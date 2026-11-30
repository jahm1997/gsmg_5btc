import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión de Movimiento F:</b> Queda zanjado el enigma de la partición de <code>salph_inner</code>: <code>p1</code> y <code>p2</code> no son dos criptogramas independientes, sino las dos líneas canónicas de un único flujo OpenSSL Base64 de 80 bytes de CT. Las frases perimetrales <i>shabef</i> describen la arquitectura del reto pero no constituyen contraseñas lineales simples por sí solas.</p>\n</div>\n</div>"

card_exp347 = """<b>Conclusión de Movimiento F:</b> Queda zanjado el enigma de la partición de <code>salph_inner</code>: <code>p1</code> y <code>p2</code> no son dos criptogramas independientes, sino las dos líneas canónicas de un único flujo OpenSSL Base64 de 80 bytes de CT. Las frases perimetrales <i>shabef</i> describen la arquitectura del reto pero no constituyen contraseñas lineales simples por sí solas.</p>
</div>
</div>

<div class="c" id="exp347" style="border-color:#8b5cf6;background:rgba(139,92,246,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#8b5cf6;color:#fff;">MOVIMIENTO G CERRADO</span> Exp 347 — Simetría Biyectiva de 91 Caracteres (dbbi &times; M91)</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> Existe una simetría exacta entre el principio de la sopa (<code>dbbi</code>, 91 caracteres con letras a..i) y el final de la Fase 3.2 (<code>M91</code>, 91 caracteres en inglés), el cual precede inmediatamente a <code>ct_p32_trailing.txt</code>. Se evaluó <code>dbbi</code> como gran entero en Base 9 y Base 10 (con las lecturas de la pista #4105 <i>"First or zero"</i>: 1-based y 0-based), derivando directamente escalares módulo la curva elíptica SECP256k1 ($N \pmod n$, $n - k$, primeros y últimos 32 bytes) contra las direcciones on-chain de Half y Lucy. Asimismo, se probaron desplazamientos polialfabéticos mod 26 (shift forward, shift backward, Vigenère y Beaufort exacto) como contraseñas para los tres candados AES reales.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Escalares SECP256k1 Directos</td><td>$N \pmod n$ en Base 9/10 (1-based y 0-based) y cortes de 32B</td><td>0 claves coincidentes con <code>1GSMG...</code> o <code>17ucy...</code></td></tr>
<tr><td>Interacción Poli-alfabética dbbi &times; M91</td><td>15 candidatos (desplazamientos, Vigenère, Beaufort)</td><td>0 textos planos legibles, 2 paddings estocásticos</td></tr>
<tr><td>Candados Evaluados</td><td><code>ct_p32_trailing.txt</code>, <code>salph_inner</code> y <code>cosmic</code></td><td>0 aperturas reales</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP347</code></td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento G:</b> Queda refutada la conjetura de que <code>dbbi</code> represente una clave privada directa en curva elíptica o que su interacción polialfabética lineal con <code>M91</code> abra <code>ct_p32_trailing.txt</code>. La simetría de 91 caracteres es estructural, no una clave directa sin transformar.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp347, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado para Exp 347.")
else:
    print("ERROR: Target no encontrado.")

