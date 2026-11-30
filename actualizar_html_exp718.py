#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = "Verso Ajedrez: Consumido en VIC</td>\n              </tr>"

new_row = """
              <tr>
                <td><b>48. <code>Entrelazado de 7 Contrase&ntilde;as Maestras, Ciaobellao y Reinserci&oacute;n de Primos</code><br><code>Exp 718</code>: Directiva del Mon&oacute;logo del Arquitecto, Fusi&oacute;n con Tail64 y KDF Acumulativo</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp718_tail64_intertwined7_and_ciaobellao.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>7 Contrase&ntilde;as Can&oacute;nicas del Puzzle (7 Familias Evaluadas):</b>
                  - <code>theseedisplanted</code>, <code>causality</code>, <code>THEMATRIXHASYOU</code>, <code>jacquefresco</code>, <code>matrixsumlist</code>, <code>yellowblueprimes</code>, <code>ciaobellao</code>.
                  - Particiones $7 \\times 13$ de $M_{91}$ y <code>dbbi</code>, y bloques de <code>Tail64</code>.<br>
                  &bull; <b>Modalidades de Entrelazado (Intertwined):</b> Trenzado round-robin car&aacute;cter a car&aacute;cter (<code>zip_longest</code>), concatenaciones con separadores can&oacute;nicos, hash chaining SHA-256 acumulativo ($H_i = \\text{SHA256}(H_{i-1} + P_i)$), y XOR de hashes de 32B.<br>
                  &bull; <b>Reinserci&oacute;n de Primos sobre Tail64 (64 chars):</b> Modulaci&oacute;n Vigen&egrave;re/Beaufort con los 18 primos b&aacute;sicos, extracci&oacute;n de subcadenas en &iacute;ndices primos, inserci&oacute;n de ceros delimitadores, y combinaciones con el token de cierre <code>ciaobellao</code>.<br>
                  &bull; <b>Or&aacute;culo de 4 Criterios:</b> Evaluaci&oacute;n contra <code>ct_p32_trailing</code>, <code>ct_salphaseion</code> y <code>ct_cosmic</code> (con comprobaci&oacute;n estricta de Criterio A: 2 claves secp256k1 de 32B).
                </td>
                <td><b>2.286 ops AES + 127 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>127 Candidatos de 7 Passwords<br>Tail64 + Primos: Evaluados<br>Ciaobellao: Evaluado</td>
              </tr>"""

if target in html:
    html_new = html.replace(target, target + new_row)
    html_path.write_text(html_new, encoding="utf-8")
    print("SUCCESS: Exp 718 successfully inserted into MAPA_GSMG.html!")
else:
    print("ERROR: Target string not found in HTML!")
