import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión de Movimiento J:</b> Se demostró el origen exacto del número 83 (el 23.º primo que dimensiona <code>cosmic.txt</code>): surge de la supresión de las 8 'c' en <code>dbbi</code> vía la involución H8. Sin embargo, dicha cadena de 83 caracteres no es la contraseña en texto claro de los candados AES, sino el factor de escala arquitectónico del criptograma cósmico.</p>\n</div>\n</div>"

card_exp351 = """<b>Conclusión de Movimiento J:</b> Se demostró el origen exacto del número 83 (el 23.º primo que dimensiona <code>cosmic.txt</code>): surge de la supresión de las 8 'c' en <code>dbbi</code> vía la involución H8. Sin embargo, dicha cadena de 83 caracteres no es la contraseña en texto claro de los candados AES, sino el factor de escala arquitectónico del criptograma cósmico.</p>
</div>
</div>

<div class="c" id="exp351" style="border-color:#6366f1;background:rgba(99,102,241,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#6366f1;color:#fff;">MOVIMIENTO K CERRADO</span> Exp 351 — Pista #4105 'First or zero' (a=0 en Base 9)</div>
<div class="p">
<p><b>Hipótesis Verificada:</b> La pista #4105 del autor (<i>&ldquo;First or zero&rdquo;</i>) define formalmente que la primera letra del alfabeto (<code>'a'</code>) toma el valor cero: <code>a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8</code>. Esto explica por qué <code>dbbi</code> carece de la letra 'o' (su cero es 'a'), y por qué 'a' aparece únicamente 3 veces en las posiciones estratégicas 17, 45 y 89. Se evaluó la cadena resultante de 91 dígitos en Base 9 (36 bytes exactos: <code>7aeb44...</code>), sus 5 ventanas deslizantes de 32 bytes en orden directo e inverso como claves crudas AES y escalares elípticos, y su ensamble con la Receta Cósmica sobre <code>salph_inner</code>, <code>ct_p32_trailing.txt</code> y <code>ct_cosmic.txt</code>.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Gran Entero Base 9 (36 bytes)</td><td>Hexadecimal, bytes crudos y lectura inversa</td><td>0 claves concordantes con Half/Lucy</td></tr>
<tr><td>Ventanas Deslizantes de 32B</td><td>Offsets 0, 1, 2, 3 y 4 probados como claves crudas</td><td>0 llaves hacia las direcciones del premio</td></tr>
<tr><td>Ensamble Receta Cósmica</td><td><code>479484</code> + <code>matrixsumlist</code> + <code>ciaobellao</code> + [Base 9]</td><td>0 aperturas reales en los 3 candados</td></tr>
<tr><td>Eventos Padding PKCS#7</td><td>3 descompresiones estocásticas auditadas</td><td>Todas identificadas como ruido nulo</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP351</code></td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento K:</b> La interpretación matemática rigurosa de <i>&ldquo;First or zero&rdquo;</i> (a=0 en Base 9) resuelve la coherencia de la numeración de <code>dbbi</code> pero no produce contraseñas directas ni claves privadas crudas para los baúles.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp351, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado para Exp 351.")
else:
    print("ERROR: Target no encontrado.")

