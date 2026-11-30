with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 692')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_693 = '''
              <tr>
                <td><b>23. <code>Descifrado Sistem&aacute;tico por la Regla de Desfase -3 y Pares Delimitadores</code><br><code>Exp 693</code>: Evaluaciones Caesar (+3/-3, +7/-7, +4/-4) y Claves Vigen&egrave;re (HKEHE, EHBEB, BEF, SHABEF)</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp693_shift3_and_delimiter_pairs_decryption.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Aplicaci&oacute;n de la Regla de Desfase -3:</b> Evaluaci&oacute;n de corrimientos de $-3$ y $+3$ derivados de la resta modular de los 5 delimitadores 'X' sobre <code>tail64</code> y <code>tail59</code>.<br>
                  &bull; <b>Claves Derivadas de los Pares Delimitadores:</b> Construcci&oacute;n de claves Vigen&egrave;re con los s&iacute;mbolos activos de los delimitadores: <code>HKEHE</code> (de $M_{91}$), <code>EHBEB</code> (de <code>dbbi</code>), <code>BEF</code> (256), <code>SHABEF</code> y <code>FDHBEF</code>.<br>
                  &bull; <b>Desfase Modular Tramo por Tramo:</b> Corrimiento diferencial de cada uno de los 5 tramos seg&uacute;n su par delimitador ancla: T0 (shift 4), T1 (shift 7), T2 (shift 1), T3 (shift 4), T4 (shift 1).<br>
                  &bull; <b>Evaluaci&oacute;n Forense:</b> <code>1.872</code> operaciones AES evaluadas sobre los 3 candados + <code>52</code> verificaciones SECP256K1 &rarr; <b>0 hits directos planos</b>.
                </td>
                <td><b>1.872 ops AES + 52 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Regla de Desfase -3<br>Claves: <code>HKEHE</code>, <code>EHBEB</code>, <code>BEF</code></td>
              </tr>'''

new_content = content[:tr_end] + row_693 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;692):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;693):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 693 injected successfully into MAPA_GSMG.html!')
