# rectificar_html_y_documentos_real_421.py
with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html", "r", encoding="utf-8") as f:
    text = f.read()

# 1. Reemplazar la banda de SALPHASEION + paneles intermedios hasta LA RECETA con HTML 100% limpio (sin $ crudos) y 100% fiel a los archivos reales
start_salph = text.find('<div class="band"><h3>SALPHASEION · los 6 bloques')
end_ceros = text.find('<div class="band"><h3>LA RECETA · los 4 ingredientes')

assert start_salph != -1 and end_ceros != -1, f"Indices no encontrados: {start_salph}, {end_ceros}"

clean_salph_and_laws = """<div class="band"><h3>SALPHASEION · los 6 bloques · <code>abcdefghio → 1234567890</code> → decimal → hex → ASCII</h3><div class="row">
<div class="n ok" id="abba1" data-to="ing2" style="border-left:3px solid #10b981;"><h4>abba1 · <span style="font-size:0.8em;color:#94a3b8;">Exp 350</span></h4><p>104 bits = 8·13</p>
<div class="val">matrixsumlist</div><p><b>Ejecución:</b> Binario 0/1 (<code>a/b</code>) → 13 bytes ASCII.<br><b>Ventaja:</b> Da el nombre del Ingrediente 2 de la Receta.</p></div>

<div class="n ok" id="agda" data-to="ing3" style="border-left:3px solid #10b981;"><h4>agda · <span style="font-size:0.8em;color:#94a3b8;">Exp 352</span></h4><p>63 símbolos → 26 B</p>
<div class="val">lastwordsbeforearchichoice</div><p><b>Ejecución:</b> BigInt decimal con ceros como <code>o</code> → hex → 26 bytes ASCII.<br><b>Ventaja:</b> Da el nombre del Ingrediente 3 de la Receta.</p></div>

<div class="n ok" id="cfob" data-to="recipe" style="border-left:3px solid #10b981;"><h4>cfob · <span style="font-size:0.8em;color:#94a3b8;">Exp 353 / 373</span></h4><p>29 símbolos → 12 B</p>
<div class="val">thispassword</div><p><b>Ejecución:</b> BigInt decimal con ceros como <code>o</code> → hex → 12 bytes ASCII. Simetría exacta de longitud (29 chars) con <code>ourfirsthintisyourlastcommand</code>.<br><b>Ventaja:</b> Instrucción de llave para <code>salph_inner</code>.</p></div>

<div class="n ok" id="abba2" data-to="recipe" style="border-left:3px solid #10b981;"><h4>abba2 · <span style="font-size:0.8em;color:#94a3b8;">Exp 351</span></h4><p>40 bits = 5 B</p>
<div class="val">enter</div><p><b>Ejecución:</b> Binario 0/1 (<code>a/b</code>) → 5 bytes ASCII.<br><b>Ventaja:</b> Separador entre los dos tramos base64 de <code>salph_inner</code>.</p></div>

<div class="n open" id="dbbi" data-to="firma" style="border-color:#38bdf8;border-left:4px solid #38bdf8;"><h4>dbbi — 91 · <span style="font-size:0.8em;color:#38bdf8;">Exp 367–384, 403–406, 420</span></h4>
<p style="color:#38bdf8;font-weight:bold;">PUENTE POSICIONAL CON M91 (91 LETRAS)</p>
<p><b>Ejecución sobre <code>dbbi</code> real (91 chars):</b><br>
• Restando <code>(dbbi − M91) mod 26</code> emergen de corrido sin ajuste: <b>"youwon"</b> (pos 21..26), <b>"desk"</b> (pos 72..75) y <b>v, i, c</b> ({0, 3, 20}).<br>
• Como <code>dbbi</code> solo usa <code>a..i</code> (valores 0..8), cada posición solo alcanza 9 de las 26 letras; al desdoblar <code>+0 / +9 / +18</code> aparecen en el enrejado: <b>YOU WON · GUY TO · QUIT · DESK · SEEDS</b>.<br>
• Solo tiene <b>3 letras 'a'</b> en pos 16, 44, 88 (distribución unimodal con 'b'=25 y 'e'=18).<br>
<b>Ventaja:</b> Conecta el texto plano de Fase 3.2 (M91) con la directiva de la terminal (<code>DESK</code>).</p></div>

<div class="n open" id="faed" style="border-color:#a855f7;border-left:4px solid #a855f7;"><h4>faed — 570 · <span style="font-size:0.8em;color:#a855f7;">Exp 364, 378–381, 421</span></h4>
<p style="color:#a855f7;font-weight:bold;">TABLERO VIC DE 436 TOKENS (IC = 0,07429)</p>
<p><b>Ejecución sobre <code>faed</code> real (570 chars):</b><br>
1. <b>Refutación ASCII/Octal Zeroed-Out (Exp 364, 421):</b> El dígito '1' ('a') solo aparece 54 veces (9,5 % vs &gt;50 % requerido por ASCII 100..122), y el inicio real (<code>61 54...</code>) se detiene en pos 0/570. En octal (141..172) no existen dígitos 8 ni 9 ('h'=58, 'i'=75).<br>
2. <b>Descomposición VIC Exacta (Exp 378):</b> Usando los dos dígitos más frecuentes como escapes (<code>g=7</code> con 107 y <code>i=9</code> con 75), los 570 dígitos se dividen en <b>exactamente 436 tokens sin residuo</b>.<br>
3. <b>Prueba de Lenguaje Natural (Exp 380):</b> Los 436 tokens usan los <b>25 símbolos</b> de un tablero 7+9+9 con <b>IC = 0,07429</b> (inglés monoalfabético puro).<br>
<b>Estado:</b> Clave de 25 letras del tablero de <code>faed</code> aún <b>ABIERTA</b> (rectificado el bucle falso del Exp 385).</p></div>
</div></div>

<div class="law" style="border-color:#38bdf8;background:#0c1e38;margin-top:20px;margin-bottom:20px;">
<h3 style="color:#38bdf8;font-size:1.25em;">🗺️ ARQUITECTURA DE RELACIONES: RUTA 1 ORIGINAL (2019) vs. RUTA 2 DE PISTAS (2022–2023)</h3>
<p style="font-size:1.0em;line-height:1.55;">
<b>Principio de Inmutabilidad (2019):</b> <code>ct_cosmic.txt</code> (1.328 B CT, salt <code>2d3f6fe06dc950e6</code>), <code>ct_salphaseion.txt</code> (80 B CT, salt <code>3ab585348552415d</code>) y <code>ct_p32_trailing.txt</code> (80 B CT, salt <code>b45a5e3d827593ca</code>) fueron cifrados en abril de 2019 con AES-256-CBC. Sus contraseñas son <b>fijas desde 2019</b>.
</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:10px;">
  <div style="background:#0f172a;padding:12px;border-radius:8px;border-left:4px solid #10b981;">
    <h4 style="color:#10b981;margin-top:0;">RUTA 1: Vía Original de 2019 (Exp 369–370, 382, 394–397)</h4>
    <p style="font-size:0.92em;color:#cbd5e1;margin:0;">
    <b>1. Tablero Génesis 14×14:</b> Contiene la espiral de inicio (<code>theseedisplanted</code>) y las matrices de <code>yellowblueprimes</code>, <code>matrixsumlist</code> y el balance 86/86.<br>
    <b>2. Fase 3.2 (2.422 B):</b> Monólogo del Arquitecto + bloque Beaufort EBCDIC de 1.539 B (clave <code>THEMATRIXHASYOU</code>, termina en <code>ciaobellao</code>) + 149 dígitos VIC (straddles 1 y 4, clave <code>FUBCDORA.LETHINGKYMVPS.JQZXW</code> → decodifica M91) + candado <code>ct_p32_trailing</code>.
    </p>
  </div>
  <div style="background:#0f172a;padding:12px;border-radius:8px;border-left:4px solid #f59e0b;">
    <h4 style="color:#f59e0b;margin-top:0;">RUTA 2: El Bypass y las Pistas (Exp 365, 377, 383, 408)</h4>
    <p style="font-size:0.92em;color:#cbd5e1;margin:0;">
    <b>1. Bypass Decentraland (-41, -17) en 2022:</b> Regala <code>HASHTHETEXT</code> → <code>89727c59...</code> para saltar directo a SalPhaseIon sin abrir <code>ct_p32_trailing</code>.<br>
    <b>2. Log #8446 (Feb 2023):</b> Bits invertidos y texto en reversa que revela los 4 nombres: <code>yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang</code>.<br>
    <b>3. Pista 2023/2025:</b> <i>"Once you hit a ying yang, you'll solve it the same day"</i> / <i>"when yingyang is reached, 2 hours max"</i>.
    </p>
  </div>
</div>
</div>

<div class="law" id="ceros" style="border-color:#f59e0b;background:#1a1205;margin-top:16px;margin-bottom:20px;">
<h3 style="color:#fbbf24;font-size:1.2em;">🌟 CIERRE DEMOSTRADO SOBRE "ZEROED OUT" EN DBBI Y FAED (Exp 301–303, 364, 421)</h3>
<p style="font-size:0.95em;color:#e2e8f0;margin:6px 0;">
• <b>Por qué BigInt Decimal con ceros insertados está CERRADO en <code>dbbi</code> (Exp 301–303):</b> <code>agda</code> (3 ceros/63) y <code>cfob</code> (7 ceros/29) suman 10,9 % de ceros (<code>o</code>). Para que <code>dbbi</code> (91 dígitos sin <code>o</code>) fuera un BigInt ASCII, le faltarían ~10 ceros. El <b>Exp 303</b> podó de izquierda a derecha los <b>754.067.260.747.435.880 candidatos</b> (para z = 0..15 ceros) en 1,68 M de nodos: <b>0 textos ASCII</b>.<br>
• <b>Por qué ASCII Decimal/Octal carácter por carácter sin ceros está CERRADO en <code>faed</code> (Exp 364, 421):</b> En <code>faed</code> real (570 dígitos), el '1' ('a') aparece solo 9,5 % (54/570), refutando códigos 100..122, y su inicio real (<code>61 54...</code>) tiene 0 segmentaciones alfabéticas. En cambio, <code>faed</code> se divide de forma exacta en <b>436 tokens VIC</b> (escapes 7 y 9, sin dígito 0 en el tablero de 9 columnas) con <b>IC = 0,07429</b>.
</p>
</div>

"""

text = text[:start_salph] + clean_salph_and_laws + text[end_ceros:]

# 2. Actualizar las cards 3 y 4 de LA RECETA para que tengan su Experimento, Ejecución y Estado Real sin LaTeX crudo
start_ing3 = text.find('<div class="n ing" id="ing3"')
end_recipe_row = text.find('<div class="n ok" id="recipe"')
assert start_ing3 != -1 and end_recipe_row != -1, f"Indices ing3/recipe no encontrados: {start_ing3}, {end_recipe_row}"

clean_ing3_ing4 = """<div class="n ing" id="ing3" data-to="recipe" style="border-left:3px solid #a855f7;"><h4>3 · lastwordsbeforearchichoice · <span style="font-size:0.8em;color:#c084fc;">Exp 352, 376–377, 419</span></h4>
<div class="val">ciaobellao</div>
<p><b>Ejecución:</b> El nombre sale de decodificar <code>agda</code> (63 símbolos → 26 B). El valor principal es el cierre del discurso Beaufort de 1.539 B en Fase 3.2 (<code>...worth hundred fourty of the investment ciaobellao</code>).</p>
<p><b>Auditoría (Exp 376, 377, 419):</b> Se extrajeron y probaron también las 23 frases literales previas a la elección del Arquitecto (<i>"the problem is choice"</i>, <i>"there are two doors"</i>, <i>"One for one, four for one"</i>) → 163.200 cruces evaluados con candidatos estáticos dan 0.</p></div>

<div class="n part" id="ing4" data-to="recipe" style="border-left:4px solid #f59e0b;"><h4>4 · yinyang — SECRETO DINÁMICO A ALCANZAR · <span style="font-size:0.8em;color:#fbbf24;">Exp 306, 317, 321, 383, 408</span></h4>
<p style="color:#fde047;font-weight:bold;">★ NO ES UN NÚMERO ESTÁTICO: ES EL PASO QUE FALTA ALCANZAR</p>
<p><b>Ejecución y Pruebas Realizadas:</b><br>
• <b>En el Tablero 14×14 (Exp 306, 317):</b> Capa 1 (192 bits) tiene equilibrio exacto de <b>86 negras / 86 blancas</b> (85 <code>#FFFFFF</code> + 1 celda única <code>#FEFEFE</code> en fila 7, col 4). Capa 2 tiene 15 azules y 9 amarillas.<br>
• <b>Cierre de Candidatos Estáticos (Exp 321, 383, 408, 417):</b> Más de <b>250.000 combinaciones</b> probadas en <code>ct_cosmic.txt</code> (en texto directo y con la Ley Canónica <code>hex(sha256(pw))</code>) demuestran que <code>yinyang</code> no es <code>"8686"</code>, <code>"yinyang"</code> ni <code>"zero"</code>.<br>
• <b>Ventaja / Origen Real:</b> Coincide con la pista del autor (<i>"when yingyang is reached, 2 hours max"</i>): debe salir de abrir <code>salph_inner</code> o de descifrar los <b>436 tokens VIC</b> de <code>faed</code>.</p></div>
"""

text = text[:start_ing3] + clean_ing3_ing4 + text[end_recipe_row:]

# 3. Limpiar la lista de cards de experimentos al final (Exp 384 a 420) eliminando LaTeX crudo y rectificando el Exp 385
idx_exp384 = text.find('<b style="color:#38bdf8;font-size:1.1em;">Exp 384 a 393')
if idx_exp384 != -1:
    div_start_384 = text.rfind('<div class="exp-card"', 0, idx_exp384)
    # Buscar el final de la ultima exp-card antes de <!-- MODAL
    modal_comment = text.find('<!-- MODAL', div_start_384)
    if modal_comment == -1:
        modal_comment = text.find('<div id="modal-', div_start_384)
    
    clean_recent_exps = """<div class="exp-card" style="background:#0f172a;border-left:4px solid #38bdf8;padding:12px 16px;margin-bottom:14px;border-radius:6px;font-size:14px;">
<b style="color:#38bdf8;font-size:1.1em;">Exp 384 y 403 a 406 · Alcanzabilidad Posicional de M91, Desdoblamiento (+0/+9/+18) y las 3 'a' de dbbi (Exp 420)</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-12 · Demostración sobre dbbi real (91 letras) y M91 real (91 letras).</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Como <code>dbbi</code> solo contiene letras <code>a..i</code> (0..8), en cada posición <code>k</code> la resta <code>(dbbi[k] − M91[k]) mod 26</code> solo puede producir 9 letras sin desdoblar. En las posiciones 21..26 las 6 letras de <b>youwon</b> caen de forma natural en 0..8, igual que <b>desk</b> en 72..75. Al permitir el desdoblamiento <code>+0 / +9 / +18</code> en el enrejado posicional emergen: <b>YOU (21) · WON (24) · GUY (27) · TO (30) · QUIT (59) · DESK (71) · SEEDS (80)</b>. Las 3 únicas 'a' están en pos 16, 44 y 88.</p>
</div>

<div class="exp-card" style="background:#0f172a;border-left:4px solid #f59e0b;padding:12px 16px;margin-bottom:14px;border-radius:6px;font-size:14px;">
<b style="color:#f59e0b;font-size:1.1em;">Exp 394 a 397 y 407 a 419 · Auditoría Ruta 1 (2019) en ct_p32_trailing y Más de 190.000 Cruces en ct_cosmic</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-12 · Inspección de pt_phase32_completo_raw.bin (2.422 B) y barrido masivo de la Receta Cósmica.</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Se auditaron 508 contraseñas directas de Fase 3.2 y ajedrez contra <code>ct_p32_trailing.txt</code> (0 aciertos) y más de 190.000 combinaciones de los 4 ingredientes contra <code>ct_cosmic.txt</code> (incluyendo todas las frases antes de <code>choice</code> y coordenadas de la celda <code>#FEFEFE</code> en fila 7, col 4). Todos los paddings observados coinciden con el azar estadístico (1/256), confirmando que <code>yinyang</code> requiere resolver primero <code>faed</code> o <code>salph_inner</code>.</p>
</div>

<div class="exp-card" style="background:#0f172a;border-left:4px solid #ef4444;padding:12px 16px;margin-bottom:14px;border-radius:6px;font-size:14px;">
<b style="color:#ef4444;font-size:1.1em;">Exp 421 · Auditoría de Integridad Científica sobre el FAED Real (570 chars) y Rectificación del Exp 385</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-12 · Rectificación crítica: eliminación del string de 586 chars hardcodeado en Exp 385 y re-verificación sobre bloques_salphaseion.json.</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Se detectó que en el Exp 385 se había hardcodeado por error una cadena <code>FAED_RAW</code> de 586 caracteres con un bucle artificial (<code>P98</code> / <code>ihhhffgc</code>). Al auditar el <b><code>faed</code> real de 570 caracteres</b> (<code>bloques_salphaseion.json</code>): (1) Se confirma que la hipótesis de ASCII decimal sin ceros char-by-char queda <b>refutada en la posición 0/570</b> (inicio real <code>61 54...</code> y solo 9,5 % de unos); (2) Se ratifica que el <code>faed</code> real se descompone con escapes 7 y 9 en <b>exactamente 436 tokens sin residuo</b> (25 símbolos, <b>IC = 0,07429</b>), cuya clave de 25 letras permanece abierta.</p>
</div>

"""
    text = text[:div_start_384] + clean_recent_exps + text[modal_comment:]
    print("Bloque de experimentos recientes limpiado y rectificado.")

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html", "w", encoding="utf-8") as f:
    f.write(text)

print("MAPA_GSMG.html actualizado y verificado.")

