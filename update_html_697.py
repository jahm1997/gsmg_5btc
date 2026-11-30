with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 696')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_697 = '''
              <tr>
                <td><b>27. <code>Desmantelamiento de la Gran Diagonal de 14 Caracteres (FUBCDORA.LETHI)</code><br><code>Exp 697</code>: El Punto Pivot (8,8), Bipartici&oacute;n 8 + 1 + 5, Anagramas 'LITHE' y 'BOARD FUC'</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp697_grand_diagonal_fubcdora_lethi.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Anatom&iacute;a de la Gran Diagonal de 14 Chars:</b> Partici&oacute;n alrededor del punto pivot decimal '.' en la celda $(8, 8)$: prefijo de 8 caracteres (<code>FUBCDORA</code>) y sufijo de 5 caracteres (<code>LETHI</code>).<br>
                  &bull; <b>Propiedades de Anagrama Exacto:</b> Demostraci&oacute;n de que <code>LETHI</code> es un anagrama biyectivo exacto de <code>LITHE</code> (con alusi&oacute;n cl&aacute;sica al r&iacute;o <i>Lethe</i>), mientras que <code>FUBCDORA</code> se descompone en <code>BOARD</code>/<code>BROAD</code> + <code>FUC</code>.<br>
                  &bull; <b>Evaluaci&oacute;n Forense:</b> 48 operaciones Direct AES (Key 32B + IV 16B) + 324 operaciones OpenSSL KDF (372 ops totales) evaluadas sobre los 3 candados &rarr; <b>0 hits directos planos</b>.
                </td>
                <td><b>372 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Diagonal 14 caracteres<br>Anagramas: <code>LITHE</code> / <code>BOARDFUC</code></td>
              </tr>'''

new_content = content[:tr_end] + row_697 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;696):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;697):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 697 injected successfully into MAPA_GSMG.html!')
