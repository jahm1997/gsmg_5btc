with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 699')
tr_end = content.find('</tr>', idx) + len('</tr>')

row_700 = '''
              <tr>
                <td><b>30. <code>El Gran Ensamblaje Maestro Unificado</code><br><code>Exp 700</code>: Fusi&oacute;n Modular faed/dbbi (48 Chars), Ensamble 64 Chars (+tail16) y Modulaci&oacute;n con Puntos Fijos (FEED/HFD/BEF)</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp700_grand_unified_master_assembly.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hito 700 - Fusi&oacute;n Can&oacute;nica de los Vectores Maestros de 48 Chars:</b> Cruce modular de <code>head48</code> (de <code>dbbi</code>, finalizando en <code>DESK</code>) con <code>kept_a_48</code> (de <code>faed</code>, derivado de los 104 primos filtrados por <code>abba1</code>).<br>
                  &bull; <b>Ensamble de 64 Caracteres y Modulaci&oacute;n con Puntos Fijos:</b> Anexi&oacute;n de <code>tail16</code> (dimensi&oacute;n IV de 16 bytes) generando candidatos de 64 caracteres (256 bits), modulados por las claves de los Puntos Fijos (<code>FEED</code>, <code>HFD</code>, <code>BEF</code>, <code>FEEDHFDB</code>, <code>FDHBEFE</code>).<br>
                  &bull; <b>Evaluaci&oacute;n Forense y Or&aacute;culo El&iacute;ptico:</b> 90 operaciones Direct AES (Key 32B + IV 16B) + 1.134 operaciones OpenSSL KDF (1.224 ops totales) + 42 verificaciones SECP256K1 sobre las billeteras de Half (1GSMG1...) y Lucy (17ucy1...) &rarr; <b>0 hits directos planos</b>.
                </td>
                <td><b>1.224 ops AES + 42 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Hito 700: Fusi&oacute;n Maestro 48B<br>Modulaci&oacute;n <code>FEED</code>/<code>BEF</code></td>
              </tr>'''

new_content = content[:tr_end] + row_700 + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;699):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;700):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exp 700 injected successfully into MAPA_GSMG.html!')
