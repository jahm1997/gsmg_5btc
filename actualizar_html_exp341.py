# -*- coding: utf-8 -*-
with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

target = 'id="exp340"'
p = html.find(target)
card_end = html.find('</div>\n</div>', p) + len('</div>\n</div>')

new_card = '''

<div class="c" id="exp341" style="border-color:#10b981;background:rgba(16,185,129,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#10b981;color:#000;">MOVIMIENTO A CERRADO</span> Exp 341 — Des-plegado Matemático de dbbi con M91 y Colapso a 63 Tokens</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> El digrafo <code>be</code> (10 apariciones en <code>dbbi</code>) actúa como los dos escapes canónicos (1 y 4) del straddling checkerboard de Fase 3.2, comprimiendo <code>dbbi</code> a 63 tokens. Se evaluó su decodificación bajo el tablero VIC del autor (<code>FUBCDORA.LETHINGKYMVPS.JQZXW</code>) y el des-plegado modular <code>P[i] = (dbbi[i] + k*9 - M91[i]) mod 26</code> para <code>k &isin; {0, 1, 2}</code> sobre la cola de 64 caracteres contra los 3 candados AES reales.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>63 Tokens VIC</td><td>Escapes b (1) y e (4) bajo 3 asignaciones de dígitos</td><td>0 claves coincidentes</td></tr>
<tr><td>Des-plegado modular</td><td><code>tail_k1</code>, <code>tail_k2</code>, alternancias de k</td><td>0 llaves concordantes con Half/Lucy</td></tr>
<tr><td>Receta 4 Ingredientes</td><td><code>479484</code> + <code>matrixsumlist</code> + <code>ciaobellao</code> + candidatos</td><td>8 descompresiones estocásticas PKCS#7 (esperadas)</td></tr>
<tr><td>Control Positivo</td><td><code>CONTROL_POSITIVO_EXP341</code></td><td><b style="color:#10b981;">100% VERIFICADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento A:</b> La compresión por escapes y los des-plegados de k*9 sobre <code>dbbi</code> y <code>M91</code> quedan matemáticamente cerrados.</p>
</div>
</div>
'''

if 'id="exp341"' not in html:
    updated_html = html[:card_end] + new_card + html[card_end:]
    with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
        f.write(updated_html)
    print('MAPA_GSMG.html actualizado exitosamente con tarjeta Exp 341.')
else:
    print('Ya existe exp341 en MAPA_GSMG.html.')

