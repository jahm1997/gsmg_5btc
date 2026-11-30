with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 690')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_691 = '''
              <tr>
                <td><b>21. <code>Bipartici&oacute;n Criptogr&aacute;fica de Tail64 en 48 Chars + 16 Chars</code><br><code>Exp 691</code>: Alineaci&oacute;n de Bloques AES (3 Bloques Payload / 1 Bloque IV) y Descifrado Directo sin KDF</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp691_aes_block_alignment_48_plus_16.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>M&eacute;trica Estricta de Bloques AES ($64 = 48 + 16$):</b> Los primeros 48 caracteres de <code>tail64</code> corresponden a 3 bloques AES de 16 bytes y terminan de manera exacta en <code>DESK</code> (<code>head48</code>). Los &uacute;ltimos 16 caracteres (<code>tail16</code>: <code>UOBXCAMVDJLQTSGA</code>) corresponden exactamente a 1 bloque AES de 16 bytes (dimensi&oacute;n nativa de un Vector de Inicializaci&oacute;n IV).<br>
                  &bull; <b>Descifrado Directo sin KDF:</b> Implementaci&oacute;n de AES-256-CBC con claves crudas de 32 bytes (derivadas de <code>head48</code>) y vectores IV crudos de 16 bytes (derivados de <code>tail16</code>), evaluando directamente la estructura de relleno PKCS#7 del texto cifrado puro.<br>
                  &bull; <b>Evaluaci&oacute;n Forense:</b> 90 operaciones Direct AES + 180 operaciones OpenSSL KDF (270 ops totales) + 2 verificaciones SECP256K1 &rarr; <b>0 hits directos</b>.
                </td>
                <td><b>270 ops AES + 2 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Bipartici&oacute;n $48 + 16 = 64$<br>Alineaci&oacute;n de Bloques AES</td>
              </tr>'''

new_content = content[:tr_end] + row_691 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;690):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;691):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 691 injected successfully into MAPA_GSMG.html!')
