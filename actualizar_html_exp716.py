#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = "Base-9 BigInt: Evaluado</td>\n              </tr>"

new_row = """
              <tr>
                <td><b>46. <code>Criptoan&aacute;lisis KPA (Tail64) y Barrido Can&oacute;nico sobre los 4 Candados</code><br><code>Exp 716</code>: Decodificaci&oacute;n Base64 OpenSSL 'Salted__', Keystream Alignment y Evaluaci&oacute;n Exhaustiva</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_exp716_kpa_tail64_and_4candados_sweep.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Carga Can&oacute;nica Base64 Decoded (4 Candados con cabecera <code>Salted__</code>):</b>
                  - <code>ct_salphaseion.txt</code>: 96B decodificados (Salt <code>3ab585348552415d</code>, CT 80B &rarr; 64B &uacute;tiles + 16B pad).
                  - <code>ct_p32_trailing.txt</code>: 96B decodificados (Salt <code>b45a5e3d827593ca</code>, CT 80B &rarr; 64B &uacute;tiles + 16B pad).
                  - <code>ct_cosmic.txt</code>: 1.344B decodificados (Salt <code>2d3f6fe06dc950e6</code>, CT 1.328B &rarr; 1.312B &uacute;tiles).
                  - <code>ct_urlblob.txt</code>: 112B decodificados (Salt <code>74c974e3f92e64b5</code>, CT 96B &rarr; 80B &uacute;tiles).<br>
                  &bull; <b>Known Plaintext Attack (KPA) sobre Tail64:</b> Evaluaci&oacute;n de <i>Tail</i><sub>64</sub> (64 chars exactos) contra los primeros 64B de <code>ct_salphaseion</code> y <code>ct_p32_trailing</code>. Entrop&iacute;a de Shannon del flujo XOR: ~5,75 - 5,84 bits/byte (ruido criptogr&aacute;fico estoc&aacute;stico); salidas CBC <i>D<sub>K</sub></i>(<i>C<sub>i</sub></i>) = <i>P<sub>i</sub></i> &oplus; <i>C</i><sub><i>i</i>-1</sub> con racha &le; 4.<br>
                  &bull; <b>Barrido de 79 Passphrases Can&oacute;nicas:</b> Cruces de geometr&iacute;a 14&times;14 (<code>BPbA</code>, <code>151140</code>, <code>PO</code>), vectores transpuestos (Beaufort 24, Vigen&egrave;re 24, Pares 48), rayos de ajedrez (<code>AEYALSO</code>, <code>bbcbbggbcbbb</code>), receta c&oacute;smica y comandos de terminal bajo <code>md='sha256'</code> y <code>md='md5'</code>.
                </td>
                <td><b>632 ops AES + 79 SECP &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>4 Candados Base64: Verificados<br>KPA Tail64: Ruido Plano<br>Passphrases: Evaluadas</td>
              </tr>"""

if target in html:
    html_new = html.replace(target, target + new_row)
    html_path.write_text(html_new, encoding="utf-8")
    print("SUCCESS: Exp 716 successfully inserted into MAPA_GSMG.html!")
else:
    print("ERROR: Target string not found in HTML!")
