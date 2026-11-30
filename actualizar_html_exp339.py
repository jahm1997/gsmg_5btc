# -*- coding: utf-8 -*-
with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

target = 'id="exp338"'
p = html.find(target)
card_end = html.find('</div>\n</div>', p) + len('</div>\n</div>')

new_card = '''

<div class="c" id="exp339" style="border-color:#38bdf8;background:rgba(56,189,248,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#38bdf8;color:#000;">MOVIMIENTO 2 CERRADO</span> Exp 339 — Sándwich Estructural de la Sopa: shabef + enter + anstoo</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> Los trozos 3 y 4 de la sopa envuelven a <code>salph_inner</code> en una estructura gramatical estricta: <code>shabef ourfirsthintisyourlastcommand</code> + <code>[blob dividido por enter]</code> + <code>shabef anstoo</code>. Se probó si <code>shabef</code> (SHA Before) opera como un KDF encadenado acumulando las respuestas anteriores (Fase 1, Fase 2, Fase 3.2, M91, Architect choice) y comandos del terminal.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Muestreado</th><th>Resultado Oráculo</th></tr>
<tr><td>Gramática Sándwich</td><td><code>SHA(hint)</code> + <code>cmd</code> + <code>SHA(ans)</code></td><td>2,965 combinaciones evaluadas</td></tr>
<tr><td>Comandos terminal</td><td><code>enter</code>, <code>\n</code>, <code>HASHTHETEXT</code>, <code>openssl</code></td><td>0 llaves concordantes con Half/Lucy</td></tr>
<tr><td>Respuestas acumuladas</td><td>Fase 1, 2, 3.2, <code>thispassword</code>, <code>ciaobellao</code></td><td>209 eventos estocásticos de padding PKCS#7 (esperado)</td></tr>
<tr><td>Control Positivo</td><td><code>CONTROL_POSITIVO_EXP339</code></td><td><b style="color:#10b981;">100% VERIFICADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento 2:</b> La secuencia de delimitadores <code>shabef...anstoo</code> no es un protocolo de derivación literal de contraseñas por combinación externa de hashes previos.</p>
</div>
</div>
'''

if 'id="exp339"' not in html:
    updated_html = html[:card_end] + new_card + html[card_end:]
    with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
        f.write(updated_html)
    print('MAPA_GSMG.html actualizado exitosamente con tarjeta Exp 339.')
else:
    print('Ya existe exp339 en MAPA_GSMG.html.')

