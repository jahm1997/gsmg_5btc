with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('Exp 685')
tr_end = content.find('</tr>', idx) + len('</tr>')

rows_to_insert = '''
              <tr>
                <td><b>16. <code>Desacoplamiento Modular y Cremallera Zipper</code><br><code>Exp 686</code>: Intercalado P0 (24 <-> 25), M&aacute;scara C&iacute;clica en P1 (39) y Pipeline salph_inner</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp686_modular_decoupling_p0_p1_zipper_pipeline.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Cremallera Sim&eacute;trica (Zipper Interleaving):</b> Entrelazado sistem&aacute;tico del per&iacute;metro P0 (24 chars) y el n&uacute;cleo interior P0 (25 chars) generando una cadena conc&eacute;ntrica de 49 caracteres.<br>
                  &bull; <b>Desacoplamiento Modular de P1 (39 chars):</b> Evaluaci&oacute;n de P1 mediante m&aacute;scara c&iacute;clica con <code>border24</code> e <code>inner25</code> bajo Vigen&egrave;re y Beaufort mod 26 y mod 9 (alfabeto nativo <code>a..i</code> = 0..8).<br>
                  &bull; <b>Cruce con Filas <code>NAMEFGHI</code> de M91:</b> Filas 4, 5 y 6 de M91 enfrentadas a las 3 filas de P1.<br>
                  &bull; <b>Pipeline de 2 Fases en <code>salph_inner</code>:</b> Evaluaci&oacute;n independiente del Bloque 1 (primeros 48 bytes Base64 = 32 bytes AES payload) y 16 verificaciones en el or&aacute;culo SECP256K1 &rarr; <code>576</code> ops AES + <code>16</code> verificaciones SECP256K1 &rarr; <b>0 hits directos</b>.
                </td>
                <td><b>576 ops AES + 16 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Cremallera 24/25<br>M&aacute;scara c&iacute;clica mod 9/26</td>
              </tr>
              <tr>
                <td><b>17. <code>An&aacute;lisis Criptogr&aacute;fico de Tail64 y Acoplamiento NAMEFGHI</code><br><code>Exp 687</code>: Simetr&iacute;a de Segmentos 8-19-12-8-12 y Sustracci&oacute;n Modular de Prefijos M91</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp687_tail64_segments_and_p1_namefghi.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>An&aacute;lisis Estructural de los 5 Tramos de s0[27:]:</b> Tramo 0 (8, <code>CPKWGBNA</code>), Tramo 1 (19, <code>DGJGDUNNVMPABTAFPAA</code>), Tramo 2 (12, <code>MJYLZBUWERDN</code>), Tramo 3 (8, <code>YDESKUOB</code>, conteniendo <code>DESK</code> intacto), Tramo 4 (12, <code>CAMVDJLQTSGA</code>). Demostrada la simetr&iacute;a de pares complementarios 8+8=16 chars y 12+12=24 chars (16+24+19 = 59 letras + 5 'X' = 64 chars).<br>
                  &bull; <b>Cifrados Can&oacute;nicos con <code>DESK</code> y <code>YOUWON</code>:</b> Evaluaci&oacute;n de Vigen&egrave;re y Beaufort sobre cada segmento individual y sobre los pares sim&eacute;tricos.<br>
                  &bull; <b>Acoplamiento del Sufijo <code>NAMEFGHI</code>:</b> Sustracci&oacute;n modular de los 8 caracteres comunes de M91 contra las posiciones 5..12 de las filas 4, 5 y 6 de <code>dbbi</code>.<br>
                  &bull; <b>Evaluaci&oacute;n Forense:</b> <code>1.296</code> operaciones AES evaluadas sobre los 3 candados objetivo + <code>36</code> verificaciones SECP256K1 &rarr; <b>0 hits directos</b>.
                </td>
                <td><b>1.296 ops AES + 36 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>5 Tramos 8-19-12-8-12<br>Acoplamiento <code>NAMEFGHI</code></td>
              </tr>'''

new_content = content[:tr_end] + rows_to_insert + content[tr_end:]

top_old = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;685):'
top_new = 'Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;687):'
if top_old in new_content:
    new_content = new_content.replace(top_old, top_new)
else:
    new_content = new_content.replace('Auditor&iacute;as Forenses 2026-11-18/19 (Exps 664&ndash;684):', top_new)

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Exps 686 and 687 injected successfully into MAPA_GSMG.html!')
