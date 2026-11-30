with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 694')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_695 = '''
              <tr>
                <td><b>25. <code>Desmantelamiento del Rinc&oacute;n 1 (Superior Izquierdo 4x4)</code><br><code>Exp 695</code>: Diagonal FUBC, dbbi 'big' (Alias Jrk Bgrt) y G&eacute;nesis Beaufort 'VOZ VEO'</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp695_top_left_corner_fubc_big.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Anatom&iacute;a del Rinc&oacute;n Superior Izquierdo:</b> Las 16 celdas iniciales portan en su diagonal <code>FUBC</code>. El tri&aacute;ngulo superior contiene las palabras de apertura <code>INC</code> (<code>IN CASE</code>), <code>GE</code> (<code>MANAGE</code>), <code>S</code> (<code>THIS</code>). El tri&aacute;ngulo inferior de <code>dbbi</code> porta <code>d</code>, <code>bb</code> y la palabra literal <code>big</code> (alias del creador en el log: <i>Jrk Bgrt / BIG</i>).<br>
                  &bull; <b>G&eacute;nesis de 'VOZ VEO' en Beaufort:</b> La resta modular celda a celda entre ambos tri&aacute;ngulos genera exactamente <code>VOZ</code> (los primeros 3 caracteres de la cabeza de $s_0$) y <code>VEO</code> (posiciones 13, 14, 25).<br>
                  &bull; <b>Evaluaci&oacute;n Forense:</b> 60 operaciones Direct AES (Key 32B + IV 16B) + 288 operaciones OpenSSL KDF (348 ops totales) evaluadas sobre los 3 candados &rarr; <b>0 hits directos planos</b>.
                </td>
                <td><b>348 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Rinc&oacute;n 1 (4x4, 16B)<br>Firma: <code>FUBC</code> / <code>big</code> / <code>VOZVEO</code></td>
              </tr>'''

new_content = content[:tr_end] + row_695 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;694):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;695):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 695 injected successfully into MAPA_GSMG.html!')
