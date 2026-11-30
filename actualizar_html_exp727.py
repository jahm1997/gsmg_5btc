#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = """<td><b>10.728 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>447 Jugadas SAN<br>Notaci&oacute;n SAN Directa: Descartada</td>
              </tr>"""

new_row = """<td><b>10.728 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>447 Jugadas SAN<br>Notaci&oacute;n SAN Directa: Descartada</td>
              </tr>
              <tr>
                <td><b>57. <code>Ajedrez Tablero 14: Variante 1.2 Notaci&oacute;n FEN de Posici&oacute;n 2x14</code><br><code>Exp 727</code>: Evaluaci&oacute;n Sistem&aacute;tica de 294 Posiciones FEN con Piezas Primas y Banderas de Turno</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_variante_1_2_fen.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hip&oacute;tesis:</b> Evaluaci&oacute;n de que la clave de <code>ct_p32_trailing</code> fuera la posici&oacute;n FEN resultante del Sad Board 2x14, colocando las 6 piezas (K, Q, R, B, N, P) sobre las columnas primas {2, 3, 5, 7, 11, 13} (y sus complementarias), con variantes de compresi&oacute;n vac&iacute;a (<code>14</code>, <code>1K12</code>), sufijos de turno (<code>w - - 0 1</code>, <code>b - - 0 1</code>) y combinaciones de bando.<br>
                  &bull; <b>Resultado:</b> 7.056 operaciones AES evaluadas bajo or&aacute;culo de doble clave privada <code>secp256k1</code> (HALF y LUCY) arrojaron 0 hits. Se descartan las configuraciones FEN 2x14 est&aacute;ticas directas.
                </td>
                <td><b>7.056 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>294 Posiciones FEN<br>FEN 2x14 Est&aacute;tico: Descartado</td>
              </tr>"""

if target in html:
    html = html.replace(target, new_row)
    html_path.write_text(html, encoding="utf-8")
    print("[OK] MAPA_GSMG.html actualizado con la tarjeta 57 (Exp 727).")
else:
    print("[ERROR] No se encontro target en MAPA_GSMG.html")
