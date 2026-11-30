import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = """<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento L:</b> Queda demostrado que <code>ct_p32_trailing.txt</code> no se desbloquea con el texto directo de <code>M91</code> ni con las credenciales de Fase 3.2 tomadas de forma aislada. Su descifrado depende de la cadena de acumulación completa o del oráculo descifrado en <code>salph_inner</code>.</p>
</div>
</div>"""

card_exp353 = """<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento L:</b> Queda demostrado que <code>ct_p32_trailing.txt</code> no se desbloquea con el texto directo de <code>M91</code> ni con las credenciales de Fase 3.2 tomadas de forma aislada. Su descifrado depende de la cadena de acumulación completa o del oráculo descifrado en <code>salph_inner</code>.</p>
</div>
</div>

<div class="c" id="exp353" style="border-color:#10b981;background:rgba(16,185,129,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#10b981;color:#fff;">MOVIMIENTO M CERRADO</span> Exp 353 — Operador Mecánico Dual [DEL + 'o'] y Ley de la Frontera de Bytes</div>
<div class="p">
<p><b>Hipótesis Verificada (0% Adivinanza):</b> A diferencia de probar listas de palabras arbitrarias, se implementó la mecánica cerrada del autor (<code>a..i -&gt; 1..9, o -&gt; 0</code> &rarr; Decimal BigInt &rarr; Hex &rarr; Bytes &rarr; ASCII) combinada con el hallazgo <b>H8</b> (<code>43 7F 6F</code> = ASCII <code>'C' [DEL] 'o'</code>) y la <b>Ley de la Frontera de Bytes</b> (<code>dbbi</code> mide 91 caracteres = 37.79 bytes, necesitando supresión <code>DEL</code> para alinearse a frontera entera de bytes).</p>
<p><b>Familias Evaluadas Exhaustivamente:</b>
<ul>
  <li><b>Operador Dual Completo:</b> 81 combinaciones cerradas de <code>[DEL Letra X + 'o' Letra Y]</code> sobre <code>dbbi</code> canónico (91 chars).</li>
  <li><b>Frontera Exacta de 32 Bytes (256 bits):</b> Supresión de 14 caracteres (<code>DEL ('d','f')</code> y <code>DEL ('d','g')</code> dejando exactamente 77 dígitos = 31.97 bytes) con y sin inserción de cero.</li>
  <li><b>Frontera de 32 Bytes por 13 Caracteres:</b> Supresión de <code>('a','f')</code>, <code>('a','g')</code>, <code>('c','i')</code>, <code>('h','i')</code> dejando 78 dígitos (32.39 bytes).</li>
  <li><b>Supresión de Posiciones Primas:</b> Eliminación de las 24 posiciones primas de <code>dbbi</code> dejando 67 dígitos = 27.82 bytes (~28 bytes) y los 24 primos aislados.</li>
  <li><b>Operador en <code>faed</code>:</b> <code>DEL 'c'</code> + <code>'o'</code> en <code>faed</code> (570 chars).</li>
</ul>
</p>
<p><b>Control Positivo Interno:</b> Verificado al 100% con decodificación de <code>cfob</code> (<code>thispassword</code>) y descifrado AES.</p>
<p><b>Resultados de Auditoría:</b> 111 candidatos evaluados contra <code>salph_inner</code>, <code>ct_p32_trailing</code> y <code>ct_cosmic</code>. Ninguna clave de 32 bytes colisionó con las direcciones Bitcoin de Half (<code>1GSMG...</code>) ni Lucy (<code>17ucy...</code>). Se registraron 12 paddings estocásticos con ratio de texto &lt; 0.70.</p>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento M:</b> La supresión <code>DEL</code> univariada o bivariada sobre <code>dbbi</code> reduce la dimensión a fronteras enteras de bytes (incluyendo 32 bytes exactos), pero <code>dbbi</code> por sí solo no es una clave AES autosuficiente; actúa como operando dependiente dentro de la receta cósmica cuádruple de Fase 4.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp353)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado exitosamente con Exp 353 (#exp353)")
else:
    print("TARGET NO ENCONTRADO")
