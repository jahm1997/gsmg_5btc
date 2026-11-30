#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = "Ciaobellao: Evaluado</td>\n              </tr>"

new_row = """
              <tr>
                <td><b>49. <code>Exploraci&oacute;n Criptoanal&iacute;tica de 'YinYang' y la Receta C&oacute;smica Maestra</code><br><code>Exp 719</code>: Hip&oacute;tesis del Hint Final de Jrk (Telegram 2023-08-06) y Barrido Masivo sobre ct_cosmic</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp719_yinyang_duality_and_final_cosmic_combine.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Pistas Cr&iacute;ticas de Jrk Bgrt (2023):</b>
                  - <i>"Once you hit a 'ying yang', you'll be able to solve it the same day."</i><br>
                  - <i>"The hardest part is done."</i> &middot; <i>"It's in front of your eyes but you're not seeing it."</i> &middot; <i>"The very last step is a true giveaway, promised."</i><br>
                  &bull; <b>4 Ingredientes Maestros del Master Hint de 161 bytes:</b>
                  - <code>yellowblueprimes</code>: 11 primos A007522 (azules 338, amarillos 659, suma 997, delta 321, <code>ESehRbDcfTg</code>).
                  - <code>matrixsumlist</code>: Sumas de fila del $14 \\times 14$ y token literal.
                  - <code>lastwordsbeforearchichoice</code>: <code>ciaobellao</code>, <code>ciaobella</code>, <code>hopeyouretheoneciaobellao</code>, <code>thispassword</code>, <code>enter</code>.
                  - <code>yinyang</code>: <code>yinyang</code>, <code>ying yang</code>, <code>yingyang</code>, <code>cosmicduality</code>, <code>halfandbetterhalf</code>.<br>
                  &bull; <b>Evaluaci&oacute;n Masiva:</b> 15.997 recetas combinadas &times; 3 formatos &times; 2 KDF (<code>sha256</code>/<code>md5</code>) sobre <code>ct_cosmic</code> (1.344B), <code>ct_salphaseion</code>, <code>ct_p32_trailing</code> y <code>ct_urlblob</code> (383.928 operaciones AES + 31.994 SECP256K1).
                </td>
                <td><b>383.928 ops AES + 31.994 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>15.997 Recetas C&oacute;smicas<br>Master Hint 161B: Evaluado<br>M&aacute;scara 196b: Evaluada</td>
              </tr>"""

if target in html:
    html_new = html.replace(target, target + new_row)
    html_path.write_text(html_new, encoding="utf-8")
    print("SUCCESS: Exp 719 successfully inserted into MAPA_GSMG.html!")
else:
    print("ERROR: Target string not found in HTML!")
