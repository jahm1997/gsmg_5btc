# -*- coding: utf-8 -*-
with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

target = 'id="exp341"'
p = html.find(target)
card_end = html.find('</div>\n</div>', p) + len('</div>\n</div>')

new_card = '''

<div class="c" id="exp342" style="border-color:#6366f1;background:rgba(99,102,241,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#6366f1;color:#000;">MOVIMIENTO B CERRADO</span> Exp 342 — Superposición Estricta de Cuadrícula Génesis y SalPhaseIon</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> El verso <i>"Roses are White but often Red... Go back to the first puzzle piece"</i> define una superposición entre la cuadrícula Génesis (14&times;14) de <code>puzzle.png</code> y <code>SalPhaselonCosmicDuality.png</code> mediada por la línea roja divisoria <code>#ED1C24</code>. Se evaluaron los vectores de celdas blancas filtradas sobre la semilla y sumas modulares contra los tres candados AES reales.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Línea roja divisoria</td><td><code>#ED1C24</code>, <code>ED1C24</code>, decimal <code>15539236</code></td><td>0 claves coincidentes</td></tr>
<tr><td>Semilla Génesis filtrada</td><td>Transición de celdas blancas y rojas</td><td>0 llaves concordantes con Half/Lucy</td></tr>
<tr><td>Receta 4 Ingredientes</td><td><code>479484</code> + <code>matrixsumlist</code> + <code>ciaobellao</code> + candidatos</td><td>13 descompresiones estocásticas PKCS#7 (esperadas)</td></tr>
<tr><td>Control Positivo</td><td><code>CONTROL_POSITIVO_EXP342</code></td><td><b style="color:#10b981;">100% VERIFICADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento B:</b> La superposición de las celdas blancas sobre la línea roja no entrega contraseñas directas para los baúles.</p>
</div>
</div>
'''

if 'id="exp342"' not in html:
    updated_html = html[:card_end] + new_card + html[card_end:]
    with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
        f.write(updated_html)
    print('MAPA_GSMG.html actualizado exitosamente con tarjeta Exp 342.')
else:
    print('Ya existe exp342 en MAPA_GSMG.html.')

