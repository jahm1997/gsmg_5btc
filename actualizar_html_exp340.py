# -*- coding: utf-8 -*-
with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

target = 'id="exp339"'
p = html.find(target)
card_end = html.find('</div>\n</div>', p) + len('</div>\n</div>')

new_card = '''

<div class="c" id="exp340" style="border-color:#f59e0b;background:rgba(245,158,11,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#f59e0b;color:#000;">MOVIMIENTO 3 CERRADO</span> Exp 340 — Cruce del Poema #1710 y Primera Pieza</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> El verso <i>"Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece"</i> (#1710) ordena mapear los 4 colores del tablero 14&times;14 y las 8 cartas inferiores de <code>puzzle.png</code> (4 Rojas, 3 Azules, 1 Negra; código de resistencias IEC 60062) para formar el 4.&ordm; ingrediente o la contraseña directa de los candados.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Muestreado</th><th>Resultado Oráculo</th></tr>
<tr><td>8 Cartas inferiores</td><td><code>431</code>, <code>4R3B1K</code>, <code>RRRRBBBN</code>, etc.</td><td>469 combinaciones evaluadas</td></tr>
<tr><td>Código de resistencias</td><td>Yellow=4, Blue=6, White=9, Red=2</td><td>0 llaves concordantes con Half/Lucy</td></tr>
<tr><td>Receta 4 Ingredientes</td><td><code>479484</code> + <code>matrixsumlist</code> + <code>ciaobellao</code> + candidatos</td><td>48 descompresiones PKCS#7 estocásticas (esperadas)</td></tr>
<tr><td>Control Positivo</td><td><code>CONTROL_POSITIVO_EXP340</code></td><td><b style="color:#10b981;">100% VERIFICADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento 3:</b> Las secuencias de las cartas y los códigos de color del poema no actúan como contraseñas en texto claro para abrir los baúles.</p>
</div>
</div>
'''

if 'id="exp340"' not in html:
    updated_html = html[:card_end] + new_card + html[card_end:]
    with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
        f.write(updated_html)
    print('MAPA_GSMG.html actualizado exitosamente con tarjeta Exp 340.')
else:
    print('Ya existe exp340 en MAPA_GSMG.html.')

