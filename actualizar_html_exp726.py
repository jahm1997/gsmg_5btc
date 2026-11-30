#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = """<td><b>21.120 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.640 Passphrases<br>lastwords: Confirmado como ingrediente acoplado</td>
              </tr>"""

new_row = """<td><b>21.120 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.640 Passphrases<br>lastwords: Confirmado como ingrediente acoplado</td>
              </tr>
              <tr>
                <td><b>56. <code>Ajedrez Tablero 14: Variante 1.1 Notaci&oacute;n SAN de Movimientos</code><br><code>Exp 726</code>: Evaluaci&oacute;n Exhaustiva de 447 Jugadas SAN Directas (Rey, Dama, Caballo, Subpromociones)</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_variante_1_1_san.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hip&oacute;tesis:</b> Evaluaci&oacute;n de que la clave de <code>ct_p32_trailing</code> fuera una jugada o secuencia de movimientos en notaci&oacute;n algebraica est&aacute;ndar (SAN) en el tablero de ancho 14 (cols <code>a..n</code>), incluyendo movimientos simples (<code>Kb1</code>, <code>Qd2</code>), capturas (<code>Qxe2</code>), secuencias (<code>1.Kb1 Qd2</code>) y subpromociones (<code>m2=N</code>).<br>
                  &bull; <b>Resultado:</b> 10.728 operaciones AES evaluadas bajo or&aacute;culo de doble clave privada <code>secp256k1</code> (HALF y LUCY) arrojaron 0 hits. Se descarta la notaci&oacute;n SAN aislada.
                </td>
                <td><b>10.728 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>447 Jugadas SAN<br>Notaci&oacute;n SAN Directa: Descartada</td>
              </tr>"""

if target in html:
    html = html.replace(target, new_row)
    html_path.write_text(html, encoding="utf-8")
    print("[OK] MAPA_GSMG.html actualizado con la tarjeta 56 (Exp 726).")
else:
    print("[ERROR] No se encontro target en MAPA_GSMG.html")
