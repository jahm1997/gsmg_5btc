import os

html_path = 'MAPA_GSMG.html'
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

target = "              </tr>\n            </table>"

row_64 = """              </tr>
              <tr>
                <td><b>64. <code>Hip&oacute;tesis Bitcoin Scripts, Opcodes &amp; Scalars de 64 Bytes</code><br><code>Exp 734</code>: Descarte del Filtro Ciego ASCII, Evaluaci&oacute;n de Opcodes (P2PKH, P2SH, Multisig 2-of-2), 64B Scalars contra Clave P=(X,Y) y Doble SHA-256 (Hash256)</b></td>
                <td>
                  &bull; <b>Script:</b> <code>exp734_bitcoin_scripts_and_hash256.py</code> (Controles Fase 2: 648B pad 8 y Fase 3.2: 2422B pad 10 &rarr; <b>PASS 2/2 100%</b>).<br>
                  &bull; <b>Eliminaci&oacute;n del Filtro Ciego de Texto ASCII:</b> Se super&oacute; la limitaci&oacute;n hist&oacute;rica de la comunidad (que descartaba decodificaciones binarias con ratio ASCII &lt; 0.70). Se construy&oacute; un evaluador nativo de estructuras Bitcoin:<br>
                  1. <i>Payloads de 64 Bytes (Two Scalars):</i> Validaci&oacute;n de dos claves privadas de 32 bytes $(k_1, k_2)$ tales que $(k_1 + k_2) \pmod n$ coincida con la clave p&uacute;blica real del premio on-chain revelada en los halvings de 2020 y 2024: $P = (X, Y)$ (donde $X=\\text{f4d1bb...}$, $Y=\\text{9c73d2...}$).<br>
                  2. <i>Opcodes Bitcoin Script:</i> Detecci&oacute;n directa de <code>OP_DUP OP_HASH160</code> (<code>76 a9</code>), Multisig 2-of-2 <code>OP_2</code> (<code>52 21</code>), P2SH <code>OP_HASH160</code> (<code>a9 14</code>) y P2SH32 <code>OP_HASH256</code> (<code>aa 20</code>).<br>
                  3. <i>Anomal&iacute;as PKCS#7:</i> Detecci&oacute;n de padding $\\ge 4$ (probabilidad aleatoria $\\le 1$ en 4 mil millones) y padding exacto de 16 bytes de <code>0x10</code> (indicador matem&aacute;tico de payload de 64B).<br>
                  &bull; <b>Resultado Experimental:</b> 780 ejecuciones criptogr&aacute;ficas sobre <code>salph_inner</code> y <code>p32_trailing</code> con KDF est&aacute;ndar y Hash256 KDF: <b>0 hits de opcodes o claves privadas directas</b>.
                </td>
                <td><b>780 Ejecuciones Criptogr&aacute;ficas &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Evaluador Bitcoin/Script: Implementado<br>Clave P=(X,Y) Halvings: Aislada e Integrada</td>
              </tr>
            </table>"""

if target in content:
    new_content = content.replace(target, row_64, 1)
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Row 64 cleanly appended to MAPA_GSMG.html!")
else:
    print("Target not found in MAPA_GSMG.html!")
