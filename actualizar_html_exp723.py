#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = """<td><b>4.048 ops AES + 249 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>506 Passphrases<br>Tail64 Proyectada 2D: Mapeada<br>Sad Board 2x14: Auditado</td>
              </tr>"""

new_row = """<td><b>4.048 ops AES + 249 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>506 Passphrases<br>Tail64 Proyectada 2D: Mapeada<br>Sad Board 2x14: Auditado</td>
              </tr>
              <tr>
                <td><b>53. <code>Receta C&oacute;smica Maestra: MatrixSumList (28 Sumas) y Balance Yin-Yang 86/86</code><br><code>Exp 723</code>: Evaluaci&oacute;n Masiva de 103.284 F&oacute;rmulas Combinatorias sobre los 4 Candados Can&oacute;nicos</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp723_cosmic_recipe_matrixsumlist_and_yinyang_8686.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Los 4 Ingredientes Fijados:</b><br>
                  - <code>yellowblueprimes</code>: 479/484 (Ulam/G&eacute;nesis, suma 963) y 659/338 (A007522, suma 997, <code>ESehRbDcfTg</code>).<br>
                  - <code>matrixsumlist</code>: La cadena can&oacute;nica de 28 sumas (14 de fila + 14 de col: <code>6108766549978798108108736759668</code>) y desgloses separados.<br>
                  - <code>lastwordsbeforearchichoice</code>: <code>ciaobellao</code> (63 d&iacute;gitos base-16 de <code>agda</code>).<br>
                  - <code>yinyang</code>: Balance medido exacto de 86 celdas negras y 86 blancas (<code>8686</code>, <code>86/86</code>, <code>86-86</code>, <code>yin86yang86</code>, <code>yinyang</code>).<br>
                  &bull; <b>Barrido Sistem&aacute;tico:</b> Evaluaci&oacute;n de las $4! = 24$ permutaciones de orden, todos los separadores est&aacute;ndar, variantes de 3 ingredientes y formas de hash (crudo, <code>sha256</code> hexdigest 64B y digest binario 32B) contra <code>ct_cosmic</code>, <code>ct_salphaseion</code>, <code>ct_p32_trailing</code> y <code>ct_urlblob</code> bajo or&aacute;culo de 4 criterios.
                </td>
                <td><b>826.272 ops AES + 41.520 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>103.284 Passphrases<br>MatrixSumList 28: Verificado<br>Balance 86/86: Barrido 100%</td>
              </tr>"""

if target in html:
    html = html.replace(target, new_row)
    html_path.write_text(html, encoding="utf-8")
    print("[OK] MAPA_GSMG.html actualizado exitosamente con la tarjeta 53 (Exp 723).")
else:
    print("[ERROR] No se encontro target exacto en MAPA_GSMG.html")
