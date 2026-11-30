#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = """<td><b>826.272 ops AES + 41.520 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>103.284 Passphrases<br>MatrixSumList 28: Verificado<br>Balance 86/86: Barrido 100%</td>
              </tr>"""

new_row = """<td><b>826.272 ops AES + 41.520 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>103.284 Passphrases<br>MatrixSumList 28: Verificado<br>Balance 86/86: Barrido 100%</td>
              </tr>
              <tr>
                <td><b>54. <code>Tuber&iacute;a Unix de Terminal: SalPhaseIon y Comandos Shell</code><br><code>Exp 724</code>: Evaluaci&oacute;n de 544 Comandos de Terminal para 'ourfirsthintisyourlastcommand'</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_frente1_terminal_unix.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hip&oacute;tesis:</b> Evaluaci&oacute;n de que la directiva de terminal Unix <code>ourfirsthintisyourlastcommand</code> en SalPhaseIon fuera el comando shell literal de hash (<code>echo -n ... | sha256sum</code>, <code>openssl dgst -sha256</code>, combinaciones con <code>enter</code> y directivas <code>shabef</code>).<br>
                  &bull; <b>Resultado:</b> Evaluaci&oacute;n de 544 candidatos directos contra los 4 candados can&oacute;nicos bajo or&aacute;culo multivariante.
                </td>
                <td><b>4.352 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>544 Passphrases<br>Tuber&iacute;a Shell: Descartada como clave directa</td>
              </tr>
              <tr>
                <td><b>55. <code>Frases Maestras del Arquitecto: lastwordsbeforearchichoice</code><br><code>Exp 725</code>: Barrido Sistem&aacute;tico de 2.640 Evaluaciones sobre las Frases de Elecci&oacute;n del Arquitecto</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_lastwords_archichoice.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hip&oacute;tesis:</b> Evaluaci&oacute;n de que el segmento <code>AGDA</code> (<code>lastwordsbeforearchichoice</code>) fuera la contrase&ntilde;a directa de <code>ct_salphaseion</code> o <code>ct_p32_trailing</code> usando frases del mon&oacute;logo (<code>ciaobellao</code>, <code>youre the one</code>) y de la escena del Arquitecto en The Matrix Reloaded (<code>hope is the quintessential human delusion</code>, <code>the problem is choice</code>, etc.).<br>
                  &bull; <b>Resultado:</b> 2.640 evaluaciones con racha de texto y validaci&oacute;n SECP256K1 arrojaron 0 hits individuales, confirmando que funciona como ingrediente acoplado y no como contrase&ntilde;a individual.
                </td>
                <td><b>21.120 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.640 Passphrases<br>lastwords: Confirmado como ingrediente acoplado</td>
              </tr>"""

if target in html:
    html = html.replace(target, new_row)
    html_path.write_text(html, encoding="utf-8")
    print("[OK] MAPA_GSMG.html actualizado exitosamente con las tarjetas 54 (Exp 724) y 55 (Exp 725).")
else:
    print("[ERROR] No se encontro target exacto en MAPA_GSMG.html")
