with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 689')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_690 = '''
              <tr>
                <td><b>20. <code>El Rect&aacute;ngulo Maestro de Beaufort 6x8 (48 Chars = 32B)</code><br><code>Exp 690</code>: Lecturas Fila/Columna/Snake y Ataque al Bloque 1 de salph_inner</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp690_beaufort_48_submatrix_core.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Descubrimiento de la Submatriz Central 6x8:</b> Las 48 celdas entre Fila 2..7 y Columna 6..13 concentran la declaraci&oacute;n nuclear del autor (<code>EPRIVATE</code>, <code>YSBELONG</code>, <code>OHALFAND</code>, <code>BETTERHA</code>, <code>RLFANDTH</code>, <code>fAEYALSO</code>).<br>
                  &bull; <b>Emergencia del N&uacute;cleo de Tail64:</b> La operaci&oacute;n Beaufort celda a celda produce las 6 filas exactas que ensamblan los tramos sim&eacute;tricos: F2 (<code>CPKWGBNA</code> = Tramo 0), F3 (<code>GJGDUNNV</code>), F4 (<code>PABTAFPA</code>), F5 (<code>AXMJYLZB</code>), F6 (<code>AUWERDNX</code>), F7 (<code>GAYDESKU</code> conteniendo <code>DESK</code> intacto).<br>
                  &bull; <b>Evaluaci&oacute;n Criptogr&aacute;fica:</b> Lectura secuencial fila por fila, columna por columna, zigzag (snake / boustrophedon), extracci&oacute;n de 32 bytes y evaluaci&oacute;n como KDF de desbloqueo para el Bloque 1 de <code>salph_inner</code> y el or&aacute;culo SECP256K1 &rarr; <code>828</code> ops AES + <code>27</code> verificaciones SECP256K1 &rarr; <b>0 hits directos</b>.
                </td>
                <td><b>828 ops AES + 27 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Rect&aacute;ngulo $6\\times 8$ (48 celdas)<br>N&uacute;cleo Beaufort de <code>tail64</code></td>
              </tr>'''

new_content = content[:tr_end] + row_690 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;689):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;690):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 690 injected successfully into MAPA_GSMG.html!')
