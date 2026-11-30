#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = "Passphrases: Evaluadas</td>\n              </tr>"

new_row = """
              <tr>
                <td><b>47. <code>Modelado de FEN y Coordenadas de Ajedrez sobre el Tablero 2&times;14 (Sad Board)</code><br><code>Exp 717</code>: Exploraci&oacute;n Exhaustiva de Rey (FUBCD) y Dama (ORACLE) contra <code>ct_p32_trailing</code></b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp717_sadboard_2x14_chess_fens_and_coords.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Modelado del Tablero $2 \\times 14$ (28 casillas):</b>
                  - Fila 0 (14 casillas): <code>FUBCDORA.LETHI</code> (contiene al Rey en <code>fubcd</code> y Dama en <code>oracle</code>).
                  - Fila 1 (14 casillas): <code>NGKYMVPS.JQZXW</code> (contiene <code>thingky mvps</code> y residuales <code>JQZXW</code>).<br>
                  &bull; <b>Generaci&oacute;n FEN Exhaustiva:</b>
                  - 2.610 configuraciones focales (Rey en <code>fubcd</code> y Dama en <code>oracle</code> en Fila 0 y Fila 1) con compresi&oacute;n est&aacute;ndar FEN y sufijos de turno (<code>w - - 0 1</code>, <code>b - - 0 1</code>, etc.).
                  - 1.920 pares de todas las $28 \\times 27$ posiciones combinadas de dos piezas sobre el tablero $2 \\times 14$.
                  - Total: 4.530 candidatos FEN &times; 3 formatos &times; 2 modos KDF (<code>sha256</code> / <code>md5</code>).<br>
                  &bull; <b>Or&aacute;culo de 4 Criterios:</b> Evaluaci&oacute;n de 2 claves privadas SECP256K1 de 32B (Criterio A, 64B crudos) contra <code>1GSMG1...</code> y <code>17ucy1...</code>, Hex-64 y ASCII.<br>
                  &bull; <b>Conclusi&oacute;n:</b> Las posiciones FEN directas de dos piezas no abren el candado; confirma anal&iacute;ticamente que el acertijo del ajedrez ya qued&oacute; consumido en la definici&oacute;n del tablero VIC que gener&oacute; $M_{91}$.
                </td>
                <td><b>54.360 ops AES + 4.530 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>4.530 FENs 2x14: Evaluados<br>Rey/Dama Focales: Descartados<br>Verso Ajedrez: Consumido en VIC</td>
              </tr>"""

if target in html:
    html_new = html.replace(target, target + new_row)
    html_path.write_text(html_new, encoding="utf-8")
    print("SUCCESS: Exp 717 successfully inserted into MAPA_GSMG.html!")
else:
    print("ERROR: Target string not found in HTML!")
