with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 695')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_696 = '''
              <tr>
                <td><b>26. <code>Desmantelamiento Acoplado de los Rincones 2 y 3 (4x4)</code><br><code>Exp 696</code>: Espejo Top-Right (M91) vs Bottom-Left (dbbi), Emergencia de 'QBRG YOUW GBNA UNNV'</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp696_corners_2_and_3_coupled.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Simetr&iacute;a Especular Exacta R2 <-> R3:</b> El Rinc&oacute;n 2 (Superior Derecho, $M_{91}$: <code>MANAKTHIVATELONG</code>) y el Rinc&oacute;n 3 (Inferior Izquierdo, <code>dbbi</code>: <code>cibfbhbbebgageeb</code>) son reflejos transpuestos perfectos.<br>
                  &bull; <b>G&eacute;nesis Simult&aacute;nea de 3 Tramos Clave:</b> La resta modular Beaufort genera en sus 4 filas: F0 (<code>QBRG</code>), F1 (<code>YOUW</code> = inicio de <code>YOUWON</code>), F2 (<code>GBNA</code> = cierre de Tramo 0 <code>CPKWGBNA</code>), F3 (<code>UNNV</code> = n&uacute;cleo de Tramo 1 <code>GJGDUNNV</code>).<br>
                  &bull; <b>Evaluaci&oacute;n Criptogr&aacute;fica:</b> 75 operaciones Direct AES (Key 32B + IV 16B) + 234 operaciones OpenSSL KDF (309 ops totales) evaluadas sobre los 3 candados &rarr; <b>0 hits directos planos</b>.
                </td>
                <td><b>309 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Espejo Rinc&oacute;n 2 $\\leftrightarrow$ Rinc&oacute;n 3<br>Emergencia: <code>YOUW</code> / <code>GBNA</code> / <code>UNNV</code></td>
              </tr>'''

new_content = content[:tr_end] + row_696 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;695):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;696):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 696 injected successfully into MAPA_GSMG.html!')
