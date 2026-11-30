import os

html_path = 'MAPA_GSMG.html'
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

target = "              </tr>\n            </table>"

row_65 = """              </tr>
              <tr>
                <td><b>65. <code>Tokens 479/484 VIC, Claves Contextuales Jrk &amp; Auditor&iacute;a Rulebook</code><br><code>Exp 735</code>: Evaluaci&oacute;n de los Flujos de 479 y 484 Tokens, Claves de GSMG/Neo, y Quarantena de Banter en Creator Intel</b></td>
                <td>
                  &bull; <b>Script:</b> <code>exp735_contextual_keys_neo_gsmg_close_friends.py</code> y <code>scratch/test_479_484_decodes.py</code> (Controles Fase 2: 648B pad 8 y Fase 3.2: 2422B pad 10 &rarr; <b>PASS 2/2 100%</b>).<br>
                  &bull; <b>Flujos de 479 y 484 Tokens:</b> Se confirm&oacute; que $(faed + dbbi) \\pmod 9$ y $(faed + col0) \\pmod 9$ tokenizados con escapes <code>('g', 'i')</code> producen con precisi&oacute;n quir&uacute;rgica <b>479 tokens</b> ($479 == \\sum \\text{Primos Amarillos}$) y <b>484 tokens</b> ($484 == \\sum \\text{Primos Azules}$) con 25 tokens &uacute;nicos (tablero VIC base 9: 7 simples + 18 compuestos).<br>
                  &bull; <b>Evaluaci&oacute;n Claves Contextuales Jrk:</b> Se evaluaron 234 variantes de <code>globallysupportingmygeneration</code> (#9047), pasaporte de Neo (#8048/#8516) y nombres de amigos cercanos (#66573) sobre los 4 candados con KDF dual (1.872 evals): <b>0 hits directos</b>.<br>
                  &bull; <b>Alineaci&oacute;n con Creator Intel (The Rulebook):</b> Se confirm&oacute; que la pista del pasaporte de Neo pertenece formalmente al <i>Banter Graveyard</i> (&sect;D, B1), mientras que las reglas rectoras obligatorias son <b>C4 (No internet / todo est&aacute; en mano)</b>, <b>C6 (Zeroed out)</b>, <b>C11 (#fefefe = 104 = 101010)</b> y <b>C15 (ASCII 127 / DEL)</b>.
                </td>
                <td><b>1.872 Evaluaciones AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Tokens 479/484: Caracterizados<br>Banter Neo: En Cuarentena (&sect;D)</td>
              </tr>
            </table>"""

if target in content:
    new_content = content.replace(target, row_65, 1)
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Row 65 cleanly appended to MAPA_GSMG.html!")
else:
    print("Target not found in MAPA_GSMG.html!")
