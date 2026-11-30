with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 688')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_689 = '''
              <tr>
                <td><b>19. <code>Acoplamiento de Anclas Diagonales (2,2)='B' y (7,7)='A'</code><br><code>Exp 689</code>: Proyecci&oacute;n EPRIVATE vs DESK y Columna 13 Vertical (EGDAHO)</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp689_anchors_2_and_7_eprivate_desk.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Identificaci&oacute;n del Ancla Dual en la Diagonal:</b> Demostraci&oacute;n de que el Tramo 0 (<code>CPKWGBNA</code>) y el Tramo 3 (<code>YDESKUOB</code> / <code>DESK</code>) son las proyecciones exactas de las celdas diagonales $(2, 2) = \\mathbf{'B'}$ (Fila 2 <code>EPRIVATE</code> $\\leftrightarrow$ Columna 2 <code>gebebbge</code>) y $(7, 7) = \\mathbf{'A'}$ (Fila 7 <code>EYALSO</code> $\\leftrightarrow$ Columna 7 <code>cbedci</code>).<br>
                  &bull; <b>Columna 13 Vertical:</b> Las celdas verticales entre Fila 2 y Fila 7 en la columna 13 forman la secuencia <code>EGDAHO</code>, que contiene expl&iacute;citamente el ingrediente can&oacute;nico <code>AGDA</code> (<code>lastwordsbeforearchichoice</code>).<br>
                  &bull; <b>Evaluaci&oacute;n Criptogr&aacute;fica:</b> Sustracci&oacute;n y adici&oacute;n modular entre <code>EPRIVATE</code> y <code>DESK</code>/<code>YOUWON</code>, cruces columnares y evaluaci&oacute;n en or&aacute;culos &rarr; <code>540</code> ops AES + <code>15</code> verificaciones SECP256K1 &rarr; <b>0 hits directos</b>.
                </td>
                <td><b>540 ops AES + 15 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Anclas $(2,2)$ y $(7,7)$<br>Columna 13: <code>EGDAHO</code></td>
              </tr>'''

new_content = content[:tr_end] + row_689 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;688):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;689):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 689 injected successfully into MAPA_GSMG.html!')
