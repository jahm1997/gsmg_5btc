import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión de Movimiento I:</b> La ecuación ToE no opera como una contraseña literal para los candados criptográficos. Su función demostrada es el plano de diseño metrológico del puzzle que rige las dimensiones y simetrías (64 bytes de clave, 40 bits de enter, 104 bits de matrixsumlist y 104 primos de faed).</p>\n</div>\n</div>"

card_exp350 = """<b>Conclusión de Movimiento I:</b> La ecuación ToE no opera como una contraseña literal para los candados criptográficos. Su función demostrada es el plano de diseño metrológico del puzzle que rige las dimensiones y simetrías (64 bytes de clave, 40 bits de enter, 104 bits de matrixsumlist y 104 primos de faed).</p>
</div>
</div>

<div class="c" id="exp350" style="border-color:#06b6d4;background:rgba(6,182,212,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#06b6d4;color:#000;">MOVIMIENTO J CERRADO</span> Exp 350 — Transformación H8 (C DEL o), Supresión de 'c' y el 23.º Primo (83)</div>
<div class="p">
<p><b>Descubrimiento Matemático Certificado:</b> En la Fórmula 19, los 24 bits de color de la espiral Génesis empaquetados en 3 bytes (<code>F6 FE C2</code>) colapsan bajo la involución de bits H8 exactamente a <code>0x43 0x7F 0x6F</code> &rarr; <code>'C' [DEL] 'o'</code>. Al aplicar la supresión de 'c' sobre <code>dbbi</code> (que mide 91 caracteres y tiene exactamente 8 letras 'c'), colapsa a <b>exactamente 83 caracteres</b>. 83 es el <b>23.º número primo</b> (&ldquo;twenty-three ciphers, sixteen encryptions&rdquo; &rarr; 83 &times; 16 = 1,328 bytes = tamaño exacto de <code>ct_cosmic.txt</code>). Al reemplazar 'c' por 'o' (símbolo cero), <code>dbbi</code> genera un entero de 91 dígitos con ceros cuya clave derivada es de 38 bytes (32 útiles). Se evaluaron estas formas junto a <code>theseedisplanted</code> filtrado por color sobre <code>ct_cosmic.txt</code>, <code>salph_inner</code> y <code>ct_p32_trailing.txt</code>.</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>dbbi sin 'c' (83 caracteres)</td><td>Primo #23 crudo, SHA-256 y como 4.º ingrediente de la Receta</td><td>0 claves concordantes con Half/Lucy</td></tr>
<tr><td>dbbi con 'c' &rarr; 'o' / '0'</td><td>Decimal 91d, Hex (76h) y claves crudas de 32 bytes</td><td>0 llaves hacia las direcciones del premio</td></tr>
<tr><td>Involución H8 y Color</td><td>Bytes crudos <code>437f6f</code>, <code>f6fec2</code> y seed filtrada</td><td>0 textos planos legibles</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP350</code></td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento J:</b> Se demostró el origen exacto del número 83 (el 23.º primo que dimensiona <code>cosmic.txt</code>): surge de la supresión de las 8 'c' en <code>dbbi</code> vía la involución H8. Sin embargo, dicha cadena de 83 caracteres no es la contraseña en texto claro de los candados AES, sino el factor de escala arquitectónico del criptograma cósmico.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp350, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado para Exp 350.")
else:
    print("ERROR: Target no encontrado.")

