with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 691')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_692 = '''
              <tr>
                <td><b>22. <code>Las Frases Maestras de M91 y Desacoplamiento del Tramo 4</code><br><code>Exp 692</code>: Proyecci&oacute;n de FUNDS TO LIVE (DFUNDSTOLIVE) vs CAMVDJLQTSGA y Cola dbbi (eeeabe)</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp692_funds_to_live_and_m91_phrases.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Identificaci&oacute;n Sem&aacute;ntica de Tramo 4:</b> Las 12 celdas del Tramo 4 de Beaufort (<code>CAMVDJLQTSGA</code>) corresponden exactamente a las celdas finales de $M_{91}$, que deletrean literalmente <code>D FUNDS TO LIVE</code> (<code>DFUNDSTOLIVE</code>).<br>
                  &bull; <b>Mapeo Integral de los 5 Tramos de Tail64 contra el Mensaje Maestro:</b> Demostraci&oacute;n de que cada tramo de la cola proyecta una frase del autor: Tramo 0 (<code>E PRIVATE</code>), Tramo 1 (<code>KEYS BELONG TO HALF AND BETTER HALF AND</code>), Tramo 2 (<code>THEY ALSO NEED</code>), Tramo 3 (<code>Y DESK UOB</code>), Tramo 4 (<code>D FUNDS TO LIVE</code>).<br>
                  &bull; <b>Evaluaci&oacute;n Criptogr&aacute;fica:</b> Evaluaci&oacute;n de frases completas, sustracci&oacute;n modular entre <code>DFUNDSTOLIVE</code> y <code>CAMVDJLQTSGA</code>, claves can&oacute;nicas <code>DESK</code>, <code>HALF</code>, <code>LUCY</code>, y la secuencia final de <code>dbbi</code> (<code>eeeabe</code>) &rarr; <code>1.584</code> ops AES + <code>44</code> verificaciones SECP256K1 &rarr; <b>0 hits directos</b>.
                </td>
                <td><b>1.584 ops AES + 44 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Tramo 4 $\\equiv$ <code>DFUNDSTOLIVE</code><br>Mapeo 5 Tramos $\\leftrightarrow$ 5 Frases</td>
              </tr>'''

new_content = content[:tr_end] + row_692 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;691):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;692):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 692 injected successfully into MAPA_GSMG.html!')
