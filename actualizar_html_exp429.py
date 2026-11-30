import os

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
html_path = os.path.join(base_dir, "MAPA_GSMG.html")

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

target_str = """• <b>Resultado Empírico de Descifrado (Exp 428):</b> Se ejecutó el testeo polialfabético de <code>faed</code> (114 símbolos de 5 bits) y candados oficiales contra las claves <code>quit</code>, <code>desk</code>, <code>seeds</code>, <code>youwon</code>, <code>thispassword</code> (Vigenère, Beaufort, XOR mod 32, BIP39 directo). <b>Resultado: 0 aciertos (IC &lt; 0.060)</b>. Queda formalmente demostrado que no se debe precipitar ataques de fuerza bruta ni asumir directivas literales sin resolver primero los fundamentos de <code>yinyang</code>, <code>dbbi</code> y <code>faed</code>.</p></div>"""

replacement_str = """• <b>Resultado Empírico de Descifrado (Exp 428):</b> Se ejecutó el testeo polialfabético de <code>faed</code> (114 símbolos de 5 bits) y candados oficiales contra las claves <code>quit</code>, <code>desk</code>, <code>seeds</code>, <code>youwon</code>, <code>thispassword</code> (Vigenère, Beaufort, XOR mod 32, BIP39 directo). <b>Resultado: 0 aciertos (IC &lt; 0.060)</b>.<br>
• <b>Auditoría Geométrica del Puente de 42 Caracteres y Transposición (Exp 429):</b><br>
  1. <b>Sustracción Nativa Pura (k=0):</b> Se demostró que tanto <b>"YOU WON"</b> (pos 21..26) como <b>"DESK"</b> (pos 71..74) surgen de forma estrictamente nativa con <code>k=0</code> (resta directa <code>(dbbi - M91) mod 26</code>), sin recurrir a desplazamientos modulares combinados.<br>
  2. <b>Pruebas de Candados:</b> Se evaluó el puente intermedio de 42 caracteres (Filas 4..9 de la retícula 13×7), derivaciones y transposición columnar sobre <code>ct_p32_trailing</code> (con oráculo multicriterio para 2 claves crudas de 32B), <code>salph_inner</code> y <code>ct_cosmic</code>. <b>Resultado: 0 aperturas directas</b>.<br>
  3. <b>Estructura de Delimitación:</b> El carácter <code>'x'</code> aparece en intervalos regulares espaciando el flujo en 6 segmentos bien definidos entre <code>YOU WON</code> y <code>DESK</code>.</p></div>"""

if target_str in content:
    content = content.replace(target_str, replacement_str)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado exitosamente con la auditoria del Exp 429.")
else:
    print("Target string no encontrado en MAPA_GSMG.html")

