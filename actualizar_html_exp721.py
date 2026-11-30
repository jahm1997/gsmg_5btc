#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = """<td><b>23.296 ops AES + 236 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.912 Passphrases<br>Sopa Cruda: Mapeada 100%<br>matrixsumlist & enter: Verificados</td>
              </tr>"""

new_row = """<td><b>23.296 ops AES + 236 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.912 Passphrases<br>Sopa Cruda: Mapeada 100%<br>matrixsumlist & enter: Verificados</td>
              </tr>
              <tr>
                <td><b>51. <code>El Nido del Conejo (Rabbit's Nest 193..196), Anomal&iacute;a Portadora y SYSTEM FAILURE</code><br><code>Exp 721</code>: Hip&oacute;tesis de las 4 Celdas Centrales, Celdas Cubiertas de Fila 6-7 y Terminal HTML</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp721_rabbits_nest_carrier_anomaly_and_covered_cells.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>An&aacute;lisis del Nido del Conejo (Poema 2020):</b> Evaluaci&oacute;n de las 4 celdas centrales del tablero $14 \\times 14$ ((6,6), (7,6), (7,7), (6,7)) que corresponden a los pasos terminales 193..196 de la espiral G&eacute;nesis (los 4 bits sobrantes tras los 192 bits de <code>theseedisplanted</code>).<br>
                  &bull; <b>16 Celdas Cubiertas por <code>SYSTEM FAILURE</code>:</b> Celdas de filas 6 y 7, cols 3 a 10 (bits <code>0xe201</code> / 57.857 y reversos <code>0x8047</code> / 32.839), Ancla #FEFEFE (Tile 164) y relaciones de posici&oacute;n.<br>
                  &bull; <b>Directivas Narrativas de Terminal HTML:</b> Barrido de frases can&oacute;nicas (<code>WARNING: carrier anomaly</code>, <code>Nine years of chaos ended. One mystery remains</code>, <code>The lights are off</code>, <code>Good luck little bunny hunter ;)</code>, <code>whiterabbit</code>, <code>Hush hush</code>) y cruces con los tokens de SalPhaseIon bajo or&aacute;culo de 4 criterios.
                </td>
                <td><b>18.936 ops AES + 872 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.367 Passphrases<br>Rabbit's Nest: Mapeado 100%<br>Celdas 193..196: Evaluadas</td>
              </tr>"""

if target in html:
    html = html.replace(target, new_row)
    html_path.write_text(html, encoding="utf-8")
    print("[OK] MAPA_GSMG.html actualizado exitosamente con la tarjeta 51 (Exp 721).")
else:
    print("[ERROR] No se encontro target exacto en MAPA_GSMG.html")
