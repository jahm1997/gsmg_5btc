import os

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
html_path = os.path.join(base_dir, "MAPA_GSMG.html")

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

target_str = """  3. <b>Estructura de Delimitación:</b> El carácter <code>'x'</code> aparece en intervalos regulares espaciando el flujo en 6 segmentos bien definidos entre <code>YOU WON</code> y <code>DESK</code>.</p></div>"""

replacement_str = """  3. <b>Estructura de Delimitación y Auditoría Exhaustiva de los 6 Segmentos (Exp 430):</b> El carácter <code>'x'</code> separa el flujo en 6 segmentos bien definidos:<br>
  &nbsp;&nbsp;• <b>Seg 1 (len 27):</b> <code>vozijbdtiqbrgveomznbcyouwon</code> (contiene la ancla <code>VIC</code> en {1,4,21} y finaliza en <b>YOU WON</b>)<br>
  &nbsp;&nbsp;• <b>Seg 2 (len 8):</b> <code>cpkwgbna</code><br>
  &nbsp;&nbsp;• <b>Seg 3 (len 19):</b> <code>dgjgdunnvmpabtafpaa</code><br>
  &nbsp;&nbsp;• <b>Seg 4 (len 12):</b> <code>mjylzbuwerdn</code><br>
  &nbsp;&nbsp;• <b>Seg 5 (len 8):</b> <code>ydeskuob</code> (contiene <b>DESK</b> nativo en pos 71..74)<br>
  &nbsp;&nbsp;• <b>Seg 6 (len 12):</b> <code>camvdjlqtsga</code><br>
  Se evaluaron individualmente y combinados frente a desplazamientos César (ROT-1..25), Atbash y como llaves en los candados oficiales con oráculo multicriterio (incluyendo 2 claves crudas SECP256k1 de 64 bytes). <b>Resultado: 0 aperturas directas</b>. Confirma que los segmentos intermedios no son contraseñas literales sino material que requiere una clave o regla de transformación adicional.</p></div>"""

if target_str in content:
    content = content.replace(target_str, replacement_str)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado exitosamente con la auditoria del Exp 430.")
else:
    print("Target string no encontrado en MAPA_GSMG.html")

