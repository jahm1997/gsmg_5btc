with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 698')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_699 = '''
              <tr>
                <td><b>29. <code>Desmantelamiento de la Constelaci&oacute;n de los 7 Puntos Fijos</code><br><code>Exp 699</code>: Columna 13 (FEED), Fila 4 (HFD), V&eacute;rtice (4,13)='D' e Identidad 'fdhbefe'</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp699_constellation_7_fixed_points_feed_hfd.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Geometr&iacute;a en 'L' de los 7 Puntos Fijos:</b> Demostraci&oacute;n de que los 7 puntos donde $u = l$ colapsan en una estructura ortogonal perfecta: Columna 13 concentra 4 puntos (<code>E, D, F, E</code> $\\equiv$ <code>FEED</code>), Fila 4 concentra 3 puntos (<code>H, F, D</code> $\\equiv$ <code>HFD</code>), intersectando en el v&eacute;rtice com&uacute;n $(4, 13) = \\mathbf{'D'}$, junto con la celda aislada $(5, 6) = \\mathbf{'B'}$.<br>
                  &bull; <b>Identidad con 'fdhbef':</b> Los 7 caracteres de los puntos fijos corresponden exactamente a la secuencia divisoria de <code>dbbi</code>: <code>fdhbef</code> + <code>E</code> (<code>64 8 256</code> + <code>E</code>).<br>
                  &bull; <b>Evaluaci&oacute;n Criptogr&aacute;fica:</b> 75 operaciones Direct AES (Key 32B + IV 16B) + 324 operaciones OpenSSL KDF (399 ops totales) evaluadas sobre los 3 candados &rarr; <b>0 hits directos planos</b>.
                </td>
                <td><b>399 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>7 Puntos Fijos $\\equiv$ <code>fdhbefe</code><br>Estructura: <code>FEED</code> + <code>HFD</code> + <code>B</code></td>
              </tr>'''

new_content = content[:tr_end] + row_699 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;698):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;699):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 699 injected successfully into MAPA_GSMG.html!')
