import re

path = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

target = """faed — 570 · <span style="font-size:0.8em;color:#a855f7;">Exp 364, 378–381, 421</span></h4>
<p style="color:#a855f7;font-weight:bold;">TABLERO VIC DE 436 TOKENS (IC = 0,07429)</p>
<p><b>Ejecución sobre <code>faed</code> real (570 chars):</b><br>
1. <b>Refutación ASCII/Octal Zeroed-Out (Exp 364, 421):</b> El dígito '1' ('a') solo aparece 54 veces (9,5 % vs &gt;50 % requerido por ASCII 100..122), y el inicio real (<code>61 54...</code>) se detiene en pos 0/570. En octal (141..172) no existen dígitos 8 ni 9 ('h'=58, 'i'=75).<br>
2. <b>Descomposición VIC Exacta (Exp 378):</b> Usando los dos dígitos más frecuentes como escapes (<code>g=7</code> con 107 y <code>i=9</code> con 75), los 570 dígitos se dividen en <b>exactamente 436 tokens sin residuo</b>.<br>
3. <b>Prueba de Lenguaje Natural (Exp 380):</b> Los 436 tokens usan los <b>25 símbolos</b> de un tablero 7+9+9 con <b>IC = 0,07429</b> (inglés monoalfabético puro).<br>
<b>Estado:</b> Clave de 25 letras del tablero de <code>faed</code> aún <b>ABIERTA</b> (rectificado el bucle falso del Exp 385).</p>"""

replacement = """faed — 570 · <span style="font-size:0.8em;color:#a855f7;">Exp 364, 378–381, 421–423</span></h4>
<p style="color:#a855f7;font-weight:bold;">TABLERO VIC RESUELTO EN 69,3% (TOP-ROW 'ESTONIA' FIJADO)</p>
<p><b>Ejecución sobre <code>faed</code> real (570 chars):</b><br>
1. <b>Estructura 7 + 9 + 9 = 25 símbolos (Exp 378, 421):</b> Con escapes '7' ('g'=107) y '9' ('i'=75), se divide en <b>436 tokens exactos con resto 0</b> e IC = 0,07429.<br>
2. <b>Resolución del Top-Row 'ESTONIA' (Exp 422–423):</b> Los 7 tokens de un solo dígito ('1','2','3','4','5','6','8') concentran <b>302 de los 436 tokens (69,3%)</b>. Token '5' (54x, 12,4%, duplicado 7x 'EE') fija 'E'. De las 720 permutaciones de bigramas en inglés, la solución matemática óptima global (Score -1118,6) fija biunívocamente: <b>1:I, 2:T, 3:A, 4:N, 5:E, 6:O, 8:S</b> (anagrama ESTONIA).<br>
3. <b>Emergencia Gramatical Inmediata:</b> Con el top-row fijado emergen secuencias y palabras en inglés claro (<code>...ONE...NOT...IS...AT...</code>, <code>...EE...ON...</code>).<br>
<b>Espacio Reducido:</b> El problema se reduce de 25! (~10^25) a optimizar únicamente las <b>18 letras restantes</b> de las filas 2 y 3 (71..79 y 91..99).</p>"""

if target in text:
    text = text.replace(target, replacement)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print("Éxito: MAPA_GSMG.html actualizado correctamente!")
else:
    print("Error: Target no encontrado.")

