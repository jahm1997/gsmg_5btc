with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 687')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_688 = '''
              <tr>
                <td><b>18. <code>Inversi&oacute;n de Bits del Autor y Recursividad Hexadecimal</code><br><code>Exp 688</code>: Decodificaci&oacute;n Bit-Reversal (Mensaje 8446), Acoplamiento 8-Bytes (WOUWETBB) y Ventanas Hex de 68 Chars</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp688_author_bitrev_and_hex_recursivity.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>M&eacute;todo Original del Autor (Mensaje #8446):</b> Inversi&oacute;n sistem&aacute;tica de los 8 bits de cada byte seguida de lectura de cadena invertida ([::-1]) sobre <code>dbbi</code>, <code>s0</code>, <code>tail64</code>, P0 (49) y P1 (39).<br>
                  &bull; <b>Acoplamiento 8-Bytes entre Tramo 0 y Tramo 3:</b> Sustracci&oacute;n modular entre <code>CPKWGBNA</code> (cols 6..13 de Fila 2 de M91: <code>E PRIVATE</code>) y <code>YDESKUOB</code> (cols 8..13 de Fila 7), revelando los patrones r&iacute;tmicos <code>WOUWETBB</code>, <code>EMGEWHZZ</code>, <code>ASOOQVBB</code> y el XOR directo de 8 bytes.<br>
                  &bull; <b>Recursividad Hexadecimal:</b> Aislamiento de los 68 caracteres hexadecimales puros de <code>dbbi</code> (34 bytes) evaluando ventanas l&iacute;der y cola de 32 bytes (64 caracteres hex) y reemplazo de separadores ternarios (g, h, i).<br>
                  &bull; <b>Evaluaci&oacute;n Forense:</b> <code>504</code> operaciones AES evaluadas sobre los 3 candados objetivo + <code>16</code> verificaciones SECP256K1 &rarr; <b>0 hits directos</b>.
                </td>
                <td><b>504 ops AES + 16 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>M&eacute;todo Mensaje #8446<br>Ventana 68 Hex (34B)</td>
              </tr>'''

new_content = content[:tr_end] + row_688 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;687):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;688):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 688 injected successfully into MAPA_GSMG.html!')
