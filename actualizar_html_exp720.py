#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = """<td><b>383.928 ops AES + 31.994 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>15.997 Recetas C&oacute;smicas<br>Master Hint 161B: Evaluado<br>M&aacute;scara 196b: Evaluada</td>
              </tr>"""

new_row = """<td><b>383.928 ops AES + 31.994 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>15.997 Recetas C&oacute;smicas<br>Master Hint 161B: Evaluado<br>M&aacute;scara 196b: Evaluada</td>
              </tr>
              <tr>
                <td><b>50. <code>Tuber&iacute;a Terminal Unix, Secuencias Binarias y Operadores Shabef de SalPhaseIon</code><br><code>Exp 720</code>: Anatom&iacute;a Decodificada de la Sopa Cruda, <code>matrixsumlist</code>, <code>enter</code> y Evaluaci&oacute;n de Transici&oacute;n</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp720_binary_streams_and_shabef_pipeline.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Demostraci&oacute;n Estructural de la Sopa Cruda (1.075 chars, 5 tramos separados por <code>z</code>):</b><br>
                  - <b>Tramo 0:</b> <code>dbbi</code> (91 chars) + <code>abba1</code> (104 bits en $a=0, b=1 \to$ <code>matrixsumlist</code>, 13B) + <code>faed</code> (570 chars).<br>
                  - <b>Tramo 1:</b> <code>agda</code> (63 d&iacute;gitos base-16 $\to$ <code>lastwordsbeforearchichoice</code>).<br>
                  - <b>Tramo 2:</b> <code>cfob</code> (29 d&iacute;gitos base-16 $\to$ <code>thispassword</code>).<br>
                  - <b>Tramo 3:</b> Directiva <code>shabefourfirsthintisyourlastcommand</code> + Ciphertext H1 (63 chars Base64 + <code>z</code> = 64 chars).<br>
                  - <b>Tramo 4:</b> <code>abba2</code> (40 bits en $a=0, b=1 \to$ <code>enter</code>, 5B) + Ciphertext H2 (64 chars Base64) + Directiva <code>shabefanstoo</code>.<br>
                  &bull; <b>Modelado de Tuber&iacute;a de Terminal:</b> Recreaci&oacute;n estricta de <code>echo -n "&lt;hint&gt;" | openssl dgst -sha256</code> con inserci&oacute;n de <code>enter</code> (newlines y retornos de carro) y combinaciones anidadas de los 4 ingredientes de la sopa con los hints can&oacute;nicos hist&oacute;ricos.<br>
                  &bull; <b>Or&aacute;culo de Evaluaci&oacute;n Recursiva:</b> Inclusi&oacute;n de disparador en bucle cerrado donde si cualquier candidato produce texto v&aacute;lido (<code>ans</code>), se deriva inmediatamente <code>sha256(ans)</code> ("shabef anstoo") y se inyecta como clave a los candados restantes.
                </td>
                <td><b>23.296 ops AES + 236 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.912 Passphrases<br>Sopa Cruda: Mapeada 100%<br>matrixsumlist & enter: Verificados</td>
              </tr>"""

if target in html:
    html = html.replace(target, new_row)
    html_path.write_text(html, encoding="utf-8")
    print("[OK] MAPA_GSMG.html actualizado exitosamente con la tarjeta 50 (Exp 720).")
else:
    print("[ERROR] No se encontro target exacto en MAPA_GSMG.html")
