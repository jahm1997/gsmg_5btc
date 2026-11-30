with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 693')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_694 = '''
              <tr>
                <td><b>24. <code>La Submatriz Cuadrada Terminal 4x4 (16 Celdas) y el Espejo TOLIVE <-> eeeabe</code><br><code>Exp 694</code>: Diagonal ETHI, Rinc&oacute;n Cuadrado 128-Bits e Identificaci&oacute;n de Bisagra UOB</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp694_corner_4x4_submatrix_and_uob.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Rinc&oacute;n Cuadrado Terminal 4x4 (16 Celdas = 16 Bytes = 128 Bits):</b> Las celdas entre Filas 10..13 y Columnas 10..13 forman una submatriz cerrada de dimensi&oacute;n nativa AES (1 bloque). La diagonal porta <code>ETHI</code> (4 letras), el tri&aacute;ngulo superior deletrea literalmente <code>TOLIVE</code> (6 letras), y el tri&aacute;ngulo inferior porta la cola de <code>dbbi</code> <code>eeeabe</code> (6 letras).<br>
                  &bull; <b>La Bisagra UOB:</b> Las celdas inmediatamente anteriores al quinto delimitador 'X' (s0[75..77]) se acoplan con las posiciones de $M_{91}$ que forman <code>ONE E</code> / <code>O NEED</code>.<br>
                  &bull; <b>Evaluaci&oacute;n Forense:</b> 60 operaciones Direct AES (Key 32B + IV 16B) + 198 operaciones OpenSSL KDF (258 ops totales) evaluadas sobre los 3 candados &rarr; <b>0 hits directos planos</b>.
                </td>
                <td><b>258 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Rinc&oacute;n $4\\times 4$ (16 celdas / 16B)<br>Espejo <code>TOLIVE</code> $\\leftrightarrow$ <code>eeeabe</code></td>
              </tr>'''

new_content = content[:tr_end] + row_694 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;693):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;694):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 694 injected successfully into MAPA_GSMG.html!')
