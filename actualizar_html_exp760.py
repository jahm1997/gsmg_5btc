import re

html_path = 'puzzles/gsmg_5btc/MAPA_GSMG.html'
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Check if Exp 760 already added
if 'Exp 760' in content:
    print("Exp 760 ya está en MAPA_GSMG.html")
    exit(0)

new_row = """<tr>
<td><b>90. <code>Decodificación Integral de puzzle.png (QR 33x33, Banner y Address) y Mapeos Triangulares 2D de dbbi (91) (Exp 760)</code></b></td>
<td>
&bull; <b>Script:</b> <code>exp760_dbbi_triangles_and_puzzle_genesis_revelations.py</code> (Controles Fase 2: 648B y Fase 3.2: 2422B PASS 2/2).<br>
&bull; <b>Hallazgos Forenses y Geométricos Decisivos de <code>puzzle.png</code>:</b><br>
1. <b>Decodificación Matemática del Código QR (Versión 4, 33&times;33):</b> Localizado en $X \in [1, 231], Y \in [1282, 1513]$ ($231 \times 231$ px, 7 px/módulo exactos). Se implementó el decodificador de matriz completa bajo estándar ISO/IEC 18004 (Nivel de Corrección L 7%, Máscara 2 <code>c % 3 == 0</code>, BCH(15,5) verificado con 0 errores), extrayendo la URL canónica: <code>https://www.blockchain.com/btc/address/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe</code>.<br>
2. <b>Banner y Dirección de Half en Texto Plano:</b> Extracción del título oficial en $Y \in [1160, 1205]$ (<code>GSMG.IO 5BTC PUZZLE CHALLENGE</code>) y de la dirección Bitcoin de Half renderizada en caracteres individuales de 25 px de altura adyacente al QR (<code>1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe</code>).<br>
3. <b>Mapeo Biyectivo 1-a-1 de <code>dbbi</code> (91) sobre el Triángulo Superior (91 celdas):</b> Extracción de los caracteres de <code>dbbi</code> correspondientes a las 12 celdas coloreadas superiores (6 azules, 6 amarillas, división 50/50 Yin-Yang) y las 12 inferiores en los 4 órdenes espaciales (Raster, Columnar, Diagonal $d = c - r$ y Antidiagonal $r + c$). Mapeo a decimales (base-1 y base-0) y cruce con la Receta Cósmica (<code>479484</code>, <code>matrixsumlist</code>, <code>ciaobellao</code>) y <code>salvation</code> (Regla C22).<br>
&bull; <b>Evaluaciones Criptográficas:</b> 3.014 candidatos únicos evaluados contra los 3 candados bajo OpenSSL EVP (sha256/md5, 54.252 op) y PBKDF2 (10.000 iteraciones, 27.126 op) &rarr; <b>81.378 evaluaciones AES-256-CBC</b>.<br>
&bull; <b>Conclusión Científica:</b> 0 hits. Se descarta que las proyecciones de <code>dbbi</code> sobre los triángulos 2D o los textos y URLs decodificados de la pieza Génesis actúen como contraseñas autónomas directas, consolidando la necesidad de aplicar la operación inversa/opcodes sobre el flujo de datos completo.
</td>
<td><b>81.378 Evaluaciones AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>3.014 Candidatos Únicos<br>QR 33&times;33 &amp; Triángulos 2D Auditado</td>
</tr>
"""

target = "</tr>\n</table>\n          </div>"
if target in content:
    content = content.replace(target, new_row + "</table>\n          </div>")
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Fila 90 añadida exitosamente a MAPA_GSMG.html")
else:
    print("Target no encontrado en MAPA_GSMG.html")
