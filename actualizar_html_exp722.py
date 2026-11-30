#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = """<td><b>18.936 ops AES + 872 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.367 Passphrases<br>Rabbit's Nest: Mapeado 100%<br>Celdas 193..196: Evaluadas</td>
              </tr>"""

new_row = """<td><b>18.936 ops AES + 872 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>2.367 Passphrases<br>Rabbit's Nest: Mapeado 100%<br>Celdas 193..196: Evaluadas</td>
              </tr>
              <tr>
                <td><b>52. <code>Proyecci&oacute;n Geom&eacute;trica de Tail64 sobre el Sad Board 2x14 y Matriz 14x14</code><br><code>Exp 722</code>: Mapeo de Coordenadas (r, c), Cifrados Cl&aacute;sicos VIC / Beaufort / Vigen&egrave;re y Evaluaci&oacute;n Multicapa</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp722_tail64_geometric_projection_and_vic_sadboard.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Anatom&iacute;a de <i>Tail</i><sub>64</sub> (64 caracteres) tras <code>YOUWON</code>:</b> Cadena determinista derivada de $(dbbi - M_{91}) \pmod{26}$.<br>
                  &bull; <b>Proyecci&oacute;n 2D Sad Board $2 \times 14$ (Alfabeto VIC de Fase 3.2):</b> Filas convertidas en bitstream de 64 bits (8 bytes: <code>bd5cf827a4731356</code> e inverso <code>42a307d85b8ceca9</code>); columnas $c_i \in [0..13]$ agrupadas en 32 pares proyectados como coordenadas $(r, c)$ y $(c, r)$ sobre la matriz $14 \times 14$, extrayendo secuencias de 32 bytes (256 bits) para evaluaci&oacute;n como escalares el&iacute;pticos SECP256K1.<br>
                  &bull; <b>Cifrados Cl&aacute;sicos con Claves de Fase 3.2:</b> Barrido de Vigen&egrave;re, Beaufort y Caesar (ROT-1..25) con keywords focales (<code>FUBCD</code>, <code>ORACLE</code>, <code>THINGKY</code>, <code>MVPS</code>, <code>SADBOARD</code>, <code>BEAUTIFUL</code>, <code>POSITION</code>, <code>ONEFORONE</code>, <code>FOURFORONE</code>) evaluados en modo directo y sha256 sobre los 4 candados can&oacute;nicos.
                </td>
                <td><b>4.048 ops AES + 249 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>506 Passphrases<br>Tail64 Proyectada 2D: Mapeada<br>Sad Board 2x14: Auditado</td>
              </tr>"""

if target in html:
    html = html.replace(target, new_row)
    html_path.write_text(html, encoding="utf-8")
    print("[OK] MAPA_GSMG.html actualizado exitosamente con la tarjeta 52 (Exp 722).")
else:
    print("[ERROR] No se encontro target exacto en MAPA_GSMG.html")
