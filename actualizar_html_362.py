with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

pos_exp361 = html.find('id="exp361"')
assert pos_exp361 != -1

target_insertion = html.find('</div>\n  </div>\n</div>\n\n<!-- MODAL')
if target_insertion == -1:
    target_insertion = html.find('</div>\n</div>\n</div>\n\n<!-- MODAL')

nuevo_exp362 = """
<div class="note" id="exp362" style="border:1px solid #38bdf8;background:#081b26;margin-top:14px;">
<b style="color:#38bdf8;font-size:1.1em;">Exp 362 · Ensamble Canónico de la Receta Cósmica (ct_cosmic)</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-11 · Evaluación exhaustiva de las 14,280 combinaciones de la Receta Cósmica con oráculo calibrado.</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Se probaron 14 variantes de <code>yellowblueprimes</code> (sumas 157/143, 479/484), <code>matrixsumlist</code>, 12 candidatos de <code>lastwordsbeforearchichoice</code> (derivados del monólogo de Fase 3.2) y 17 variantes de <code>yinyang</code> sobre <code>ct_cosmic.txt</code>.</p>
<table style="width:100%;font-size:0.85em;margin-top:6px;border-collapse:collapse;">
<tr style="border-bottom:1px solid #1e354a;color:#38bdf8;"><th>Parámetro</th><th>Espacio Muestreado</th><th>Resultado Oráculo</th></tr>
<tr><td>Combinaciones Totales</td><td>14 YBP × 12 LW × 17 YY × 5 Separadores</td><td>14,280 combinaciones evaluadas</td></tr>
<tr><td>KDFs Probados</td><td>OpenSSL EVP SHA-256 y MD5</td><td>214 paddings estocásticos (~1/256 esperado)</td></tr>
<tr><td>Aciertos Reales</td><td>Oráculo calibrado (racha &ge; 24)</td><td>0 aperturas directas</td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión Exp 362:</b> Ratifica la profecía del autor (<i>'Once you hit a ying yang, you'll solve it the same day'</i> / <i>'when yingyang is reached, 2 hours max'</i>). El cuarto ingrediente <code>yinyang</code> no es un texto trivial estático del tablero, sino el secreto dinámico que desbloquea <code>salph_inner</code> o la traducción de <code>faed</code>.</p>
</div>
"""

html_updated = html[:target_insertion] + nuevo_exp362 + html[target_insertion:]
with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(html_updated)
print("MAPA_GSMG.html actualizado con Exp 362!")

