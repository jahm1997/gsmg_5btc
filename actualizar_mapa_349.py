import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión Teórica:</b> La ecuación ToE no era un acertijo aislado de Fase 2: es el plano maestro que dimensiona con precisión matemática milimétrica cada componente de SalPhaseIon, la matriz Génesis y los dos baúles de 64 bytes que custodian las claves de 5 BTC.</p>\n</div>\n</div>"

card_exp349 = """<b>Conclusión Teórica:</b> La ecuación ToE no era un acertijo aislado de Fase 2: es el plano maestro que dimensiona con precisión matemática milimétrica cada componente de SalPhaseIon, la matriz Génesis y los dos baúles de 64 bytes que custodian las claves de 5 BTC.</p>
</div>
</div>

<div class="c" id="exp349" style="border-color:#eab308;background:rgba(234,179,8,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#eab308;color:#000;">MOVIMIENTO I CERRADO</span> Exp 349 — La Ecuación ToE y el Invariante Sagrado 104 sobre los Candados AES</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> A partir de los valores de la Teoría del Todo certificados en la Fórmula 20 (<code>S=32</code>, <code>H=-42</code>, <code>X=137</code>, <code>Q=82</code>, <code>B=26/-16</code>, <code>Y=9</code>, <code>15</code>, <code>0</code>, e invariante <code>|2S+4H|=104</code>), se evaluaron las secuencias numéricas evaluadas, los literales de la ecuación <code># X 2 S H 4 Y 0 Q B 15 #</code> y la integración del Invariante 104 y punteros ToE como 4.º ingrediente de la Receta Cósmica sobre <code>salph_inner</code>, <code>ct_p32_trailing.txt</code> y <code>ct_cosmic.txt</code>.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Secuencias Numéricas ToE</td><td>Vectores evaluados con separadores canónicos (espacio, coma, colon)</td><td>0 claves coincidentes con Half/Lucy</td></tr>
<tr><td>Literales de la Ecuación</td><td>Variantes mayúsculas/minúsculas y pistas de texto (Blowfish, etc.)</td><td>0 textos planos legibles</td></tr>
<tr><td>Ensamble ToE &times; Receta Cósmica</td><td><code>479484</code> + <code>matrixsumlist</code> + <code>ciaobellao</code> + [104, 82, 32, 137]</td><td>0 aperturas reales en los 3 candados</td></tr>
<tr><td>Eventos Padding PKCS#7</td><td>15 descompresiones estocásticas auditadas</td><td>Todas identificadas como ruido nulo</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP349</code></td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento I:</b> La ecuación ToE no opera como una contraseña literal para los candados criptográficos. Su función demostrada es el plano de diseño metrológico del puzzle que rige las dimensiones y simetrías (64 bytes de clave, 40 bits de enter, 104 bits de matrixsumlist y 104 primos de faed).</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp349, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado para Exp 349.")
else:
    print("ERROR: Target no encontrado.")

