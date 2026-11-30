import os

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
html_path = os.path.join(base_dir, "MAPA_GSMG.html")

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

# Buscamos la seccion de dbbi y faed para insertar la auditoria del experimento
target_str = """• <b>Salida Funcional de Autor:</b> La directiva completa de terminal es: <b>"YOU WON ... QUIT ... FEAD ... DESK ... SEEDS"</b>.<br>
Confirma biunívocamente que <code>dbbi</code> es el mapa de instrucciones que ordena al jugador dirigirse al bloque <code>faed</code> para extraer la clave de los candados.</p></div>"""

replacement_str = """• <b>Salida Funcional de Autor y Auditoría Crítica (Exp 427-428):</b> La directiva modular observada fue: <b>"YOU WON ... QUIT ... FEAD ... DESK ... SEEDS"</b>.<br>
<span style="color:#f59e0b;font-weight:bold;">[!] ALERTA CIENTÍFICA DE RIGOR:</span> Observación crítica de jahm1997: el bloque real se llama <code>faed</code>, no <code>fead</code>. La discrepancia en las letras 64..67 (<code>FEAD</code> vs <code>FAED</code>) advierte que forzar una interpretación de anagrama es un sesgo prematuro.<br>
• <b>Resultado Empírico de Descifrado (Exp 428):</b> Se ejecutó el testeo polialfabético de <code>faed</code> (114 símbolos de 5 bits) y candados oficiales contra las claves <code>quit</code>, <code>desk</code>, <code>seeds</code>, <code>youwon</code>, <code>thispassword</code> (Vigenère, Beaufort, XOR mod 32, BIP39 directo). <b>Resultado: 0 aciertos (IC &lt; 0.060)</b>. Queda formalmente demostrado que no se debe precipitar ataques de fuerza bruta ni asumir directivas literales sin resolver primero los fundamentos de <code>yinyang</code>, <code>dbbi</code> y <code>faed</code>.</p></div>"""

if target_str in content:
    content = content.replace(target_str, replacement_str)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado exitosamente con la auditoria del Exp 428.")
else:
    print("Target string no encontrado en MAPA_GSMG.html")

