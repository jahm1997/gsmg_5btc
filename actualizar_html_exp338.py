# -*- coding: utf-8 -*-
with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

target = 'exp185_187'
p = html.find(target)
card_end = html.find('</div>\n</div>\n</div>', p)

new_card = '''

<div class="c" id="exp338" style="border-color:#ec4899;background:rgba(236,72,153,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#ec4899;color:#000;">MOVIMIENTO 1 CERRADO</span> Exp 338 — Plegado Matemático de dbbi con M91 y Descompresión de la Cola de 64 Caracteres</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> La firma <code>v, i, c</code> en {1},{4},{21} y <code>youwon</code> en 22..27 obtenida de <code>(dbbi - M91) mod 26</code> deja una cola exacta de 64 caracteres (<code>pos 28..91</code>). Se evaluó si dicha cola estructurada en grilla 8 &times; 8 (con columnas destacadas como <code>bdbmesmg</code> y <code>nutjrkva</code> &rarr; <code>jrkva</code>), o la decodificación de <code>dbbi</code> en base 9 (36 bytes) y base 10 (reemplazando los 10 digrafos <code>be</code> por ceros) abren directamente los candados AES o actúan como 4.&ordm; ingrediente de la receta.</p>
<table>
<tr><th>Parámetro</th><th>Valor Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Firma M91</td><td><code>youwon</code> en {22..27} + cola 64 chars</td><td>Evaluado en 4 orientaciones (filas, cols, diags)</td></tr>
<tr><td>Grilla 8&times;8</td><td>Cols <code>bdbmesmg</code> y <code>nutjrkva</code></td><td>0 llaves concordantes con Half/Lucy</td></tr>
<tr><td>Base 9 / Base 10</td><td><code>b9</code> (36B) y <code>b10</code> (34B con 10 ceros)</td><td>17 coincidencias estocásticas de padding PKCS#7 (ruido)</td></tr>
<tr><td>Receta 4 Ingredientes</td><td><code>479484</code> + <code>matrixsumlist</code> + <code>ciaobellao</code> + candidatos</td><td>0 hits decisivos</td></tr>
<tr><td>Control Positivo</td><td><code>CONTROL_POSITIVO_EXP338</code></td><td><b style="color:#10b981;">100% VERIFICADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento 1:</b> El recuadro del mapa (línea 2274) queda formalmente testeado y cerrado. La cola de 64 caracteres no es la contraseña en texto claro ni la clave AES cruda directa.</p>
</div>
</div>
'''

if 'id="exp338"' not in html:
    updated_html = html[:card_end] + new_card + html[card_end:]
    with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
        f.write(updated_html)
    print('MAPA_GSMG.html actualizado exitosamente con tarjeta Exp 338.')
else:
    print('Ya existe exp338 en MAPA_GSMG.html.')

