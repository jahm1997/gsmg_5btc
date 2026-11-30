with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 697')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_698 = '''
              <tr>
                <td><b>28. <code>Desmantelamiento de faed (570 Chars) y el Filtro Biyectivo abba1 (104 Primos)</code><br><code>Exp 698</code>: Los 104 Primos Anat&oacute;micos, Bipartici&oacute;n 48 'a' vs 56 'b', y Acoplamiento con head48</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp698_faed_104_primes_and_abba1_filter.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Identidad Fundamental $104 = 104$:</b> Demostraci&oacute;n de que los 104 n&uacute;meros primos existentes hasta 570 corresponden 1 a 1 con la longitud en bits de <code>abba1</code> (<code>matrixsumlist</code>, 104 bits).<br>
                  &bull; <b>Extracci&oacute;n y Filtro Biyectivo:</b> Al filtrar los 104 s&iacute;mbolos primos de <code>faed</code> seg&uacute;n los bits de <code>abba1</code>, emergen exactamente <b>48 caracteres para el s&iacute;mbolo 'a'</b> (<code>kept_a_48</code>, dimensi&oacute;n id&eacute;ntica a <code>head48</code> de <code>tail64</code> y a 1 bloque base64 de OpenSSL) y <b>56 caracteres para 'b'</b> (<code>kept_b_56</code>).<br>
                  &bull; <b>Acoplamiento con <code>head48</code> y <code>shabefanstoo</code>:</b> Sustracci&oacute;n y adici&oacute;n modular entre <code>kept_a_48</code> y <code>head48</code>, evaluaci&oacute;n de descifrado directo AES-256-CBC y OpenSSL KDF &rarr; <code>36</code> ops Direct AES + <code>252</code> ops OpenSSL KDF (288 ops totales) + <code>4</code> verificaciones SECP256K1 &rarr; <b>0 hits directos planos</b>.
                </td>
                <td><b>288 ops AES + 4 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>104 Primos $\\equiv$ 104 bits <code>abba1</code><br>Partici&oacute;n: 48 'a' y 56 'b'</td>
              </tr>'''

new_content = content[:tr_end] + row_698 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;697):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;698):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 698 injected successfully into MAPA_GSMG.html!')
