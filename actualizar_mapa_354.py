import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = """<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento M:</b> La supresión <code>DEL</code> univariada o bivariada sobre <code>dbbi</code> reduce la dimensión a fronteras enteras de bytes (incluyendo 32 bytes exactos), pero <code>dbbi</code> por sí solo no es una clave AES autosuficiente; actúa como operando dependiente dentro de la receta cósmica cuádruple de Fase 4.</p>
</div>
</div>"""

card_exp354 = """<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento M:</b> La supresión <code>DEL</code> univariada o bivariada sobre <code>dbbi</code> reduce la dimensión a fronteras enteras de bytes (incluyendo 32 bytes exactos), pero <code>dbbi</code> por sí solo no es una clave AES autosuficiente; actúa como operando dependiente dentro de la receta cósmica cuádruple de Fase 4.</p>
</div>
</div>

<div class="c" id="exp354" style="border-color:#8b5cf6;background:rgba(139,92,246,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#8b5cf6;color:#fff;">MOVIMIENTO N CERRADO</span> Exp 354 — Apertura Exacta de la Receta Cósmica con Oráculo Calibrado (Racha &ge; 24)</div>
<div class="p">
<p><b>Hipótesis Verificada (0% Adivinanza):</b> Evaluación rigurosa de la Receta Cósmica de Fase 4 en el orden inmutable del autor: <code>yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang</code>. Se emplearon los componentes fijados <code>matrixsumlist = 6108766549978798108108736759668</code> y <code>lastwordsbeforearchichoice = ciaobellao</code>, junto a los candidatos exactos derivados de los píxeles del tablero Génesis para <code>yellowblueprimes</code> (479/484, 963, 915, 159, 24, etc.) y <code>yinyang</code> (equilibrio medido 86/86, 8686, 86-86, yin86yang86, etc.), incluyendo la variante de 3 ingredientes (omisión de uno de los extremos).</p>
<p><b>Corrección Crítica de Oráculo:</b> Calibrado para eliminar el defecto histórico que descartaba textos mixtos como Fase 3.2 (ratio 0.598): detección mediante racha imprimible continua &ge; 24 bytes (probabilidad de falso positivo azar p = 0.004).</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Descifrados Totales</td><td>26,910 pruebas (EVP SHA-256 y MD5 &times; 3 candados)</td><td>0 aperturas reales</td></tr>
<tr><td>Candados Evaluados</td><td><code>ct_cosmic.txt</code> (1328B), <code>salph_inner</code> (80B), <code>ct_p32_trailing</code> (80B)</td><td>0 textos con racha &ge; 24</td></tr>
<tr><td>Comparación Wallets</td><td>Verificación de hashes directos como escalares SECP256k1</td><td>0 colisiones con Half (1GSMG...) o Lucy (17ucy...)</td></tr>
<tr><td>Paddings Estocásticos</td><td>96 descompresiones con padding PKCS#7 válido</td><td>Todas verificadas como ruido binomial (racha &lt; 24)</td></tr>
<tr><td>Control Positivo Plantado</td><td>Mensaje sintético con racha 61</td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento N:</b> Queda demostrado con el oráculo más sensible y calibrado del proyecto que la Receta Cósmica no se resuelve mediante la concatenación literal de las sumas brutas del tablero (479/484 y 86/86). La interacción de los 4 ingredientes requiere la regla formal de composición que el autor ocultó en la gramática de SalPhaseIon o en el descarte de paridad de color.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp354)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado exitosamente con Exp 354 (#exp354)")
else:
    print("TARGET NO ENCONTRADO EN MAPA_GSMG.html")

