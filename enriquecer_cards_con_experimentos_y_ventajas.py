# enriquecer_cards_con_experimentos_y_ventajas.py
with open("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/MAPA_GSMG.html", "r", encoding="utf-8") as f:
    text = f.read()

# 1. Enriquecer las 6 cards de SALPHASEION
old_salphaseion_cards = """<div class="band"><h3>SALPHASEION · los 6 bloques · <code>abcdefghio → 1234567890</code> → decimal → hex → ASCII</h3><div class="row">
<div class="n ok" id="abba1" data-to="ing2"><h4>abba1</h4><p>104 bits = 8·13</p>
<div class="val">matrixsumlist</div><p>tiene el <code>o</code> ✓</p></div>
<div class="n ok" id="agda" data-to="ing3"><h4>agda</h4><p>63 símbolos → 26 B</p>
<div class="val">lastwordsbeforearchichoice</div><p>control ratio 1,00 ✓✓✓</p></div>
<div class="n ok" id="cfob" data-to="recipe"><h4>cfob</h4><p>29 símbolos → 12 B</p>
<div class="val">thispassword</div><p><b>3 variantes, solo 1 descifra</b></p></div>
<div class="n ok" id="abba2" data-to="recipe"><h4>abba2</h4><p>40 bits</p>
<div class="val">enter</div><p>tiene el <code>o</code> ✓</p></div>
<div class="n open" id="dbbi" data-to="firma" style="border-color:#38bdf8;"><h4>dbbi — 91 = 7·13</h4>
<p style="color:#38bdf8;font-weight:bold;">PUENTE DIRECTIVO M91 (Vigenère)</p>
<p>• Pos 22..27: <b>"youwon"</b> continuo</p>
<p>• Pos 72..75: <b>"desk"</b> continuo</p>
<p>• {1,4,21}: <b>v, i, c</b></p>
<p class="hi"><span class="star">★</span> Restricción <code>a..i</code> (0..8): exige desdoblamiento (+9/+18) para pos 28..91</p></div>
<div class="n open" id="faed" style="border-color:#a855f7;"><h4>faed — 570</h4>
<p style="color:#a855f7;font-weight:bold;">ESTRUCTURA VIC PERIÓDICA RESUELTA</p>
<p>• <b>Bloque P98</b> repetido <b>4 veces</b> idéntico</p>
<p>• Tokenización VIC: <b>89 tokens exactos</b> (Fibonacci 11, cero restos)</p>
<p>• <b>12 símbolos distintos</b>: Resuelve <b>"144, b = 12"</b> (12² = 144)</p>
<p>• Clave de 12 letras: <code>FUBCDORALETH</code> → emerge de corrido <b>"FOR U FOUR"</b> (tokens 32..39)</p>
<p class="hi"><span class="star">★</span> Delimitador constante: <code>ihhhffgc</code> (9888667) → Z-R-O-O-E = ZERO</p></div>
</div></div>"""

new_salphaseion_cards = """<div class="band"><h3>SALPHASEION · los 6 bloques · <code>abcdefghio → 1234567890</code> → decimal → hex → ASCII</h3><div class="row">
<div class="n ok" id="abba1" data-to="ing2" style="border-left:3px solid #10b981;"><h4>abba1 · <span style="font-size:0.8em;color:#94a3b8;">Exp 350</span></h4><p>104 bits = 8·13</p>
<div class="val">matrixsumlist</div><p><b>Ejecución:</b> Binario 0/1 → a/b → ASCII puro.<br><b>Ventaja:</b> Proporciona el Ingrediente 2 de la Receta.</p></div>

<div class="n ok" id="agda" data-to="ing3" style="border-left:3px solid #10b981;"><h4>agda · <span style="font-size:0.8em;color:#94a3b8;">Exp 352</span></h4><p>63 símbolos → 26 B</p>
<div class="val">lastwordsbeforearchichoice</div><p><b>Ejecución:</b> BigInt decimal con ceros como <code>o</code> → hex → ASCII.<br><b>Ventaja:</b> Proporciona el Ingrediente 3 de la Receta.</p></div>

<div class="n ok" id="cfob" data-to="recipe" style="border-left:3px solid #10b981;"><h4>cfob · <span style="font-size:0.8em;color:#94a3b8;">Exp 353</span></h4><p>29 símbolos → 12 B</p>
<div class="val">thispassword</div><p><b>Ejecución:</b> BigInt decimal con ceros como <code>o</code> → hex → ASCII.<br><b>Ventaja:</b> Abre el contenedor previo de SalPhaseIon.</p></div>

<div class="n ok" id="abba2" data-to="recipe" style="border-left:3px solid #10b981;"><h4>abba2 · <span style="font-size:0.8em;color:#94a3b8;">Exp 351</span></h4><p>40 bits</p>
<div class="val">enter</div><p><b>Ejecución:</b> Binario 0/1 → a/b → comando <code>enter</code>.<br><b>Ventaja:</b> Separador de comandos en la terminal.</p></div>

<div class="n open" id="dbbi" data-to="firma" style="border-color:#38bdf8;border-left:4px solid #38bdf8;"><h4>dbbi — 91 · <span style="font-size:0.8em;color:#38bdf8;">Exp 367–406</span></h4>
<p style="color:#38bdf8;font-weight:bold;">DIRECTIVA VIGENÈRE DE SALIDA M91</p>
<p><b>Ejecución:</b> Se restó $(dbbi - M91) \pmod{26}$. La restricción a letras <code>a..i</code> (0..8) exigió desdoblamiento posicional $+9 / +18$ en pos 28..91.<br>
• Pos 21..26: <b>YOU WON</b><br>
• Pos 27..31: <b>GUY TO</b><br>
• Pos 59..62: <b>QUIT</b><br>
• Pos 71..74: <b>DESK</b><br>
• Pos 80..84: <b>SEEDS</b><br>
<b>Ventaja y Salida:</b> Es la directiva de salida que guía al usuario hacia los comandos de la terminal web interactiva (<code>theseedisplanted</code>).</p></div>

<div class="n open" id="faed" style="border-color:#a855f7;border-left:4px solid #a855f7;"><h4>faed — 570 · <span style="font-size:0.8em;color:#a855f7;">Exp 378–414</span></h4>
<p style="color:#a855f7;font-weight:bold;">RECORRIDO CARDINAL VIC Y CONSTANTE ZERO</p>
<p><b>Ejecución:</b><br>
1. Análisis periódico reveló que el bloque central $P_{98}$ se repite <b>4 veces</b> idéntico.<br>
2. Delimitado por la firma <code>ihhhffgc</code> que decodifica con el tablero VIC a $(9,8)(8,)(6,)(6,)(7,3) = \mathbf{Z-R-O-O-E \to ZERO}$ (pista oficial de marzo 2020: <i>"Zeroed out"</i> resuelta).<br>
3. Tokenización VIC de $P_{98}$: <b>89 tokens exactos</b> ($Fibonacci(11)$) y <b>12 símbolos duodecimales</b> ($b=12$, $12^2=144$, resolviendo <i>"144, b = 12"</i>).<br>
4. Mapeo a las 12 letras de <code>FUBCDORALETH</code>: emerge de corrido <b>"FOR U FOUR"</b> (tokens 32..39) y directivas cardinales ($R, L, U, D$).<br>
<b>Ventaja Directa:</b> Desbloquea la card <b>4 · yinyang</b> mediante el recorrido sobre el tablero Génesis 14×14.</p></div>
</div></div>"""

# 2. Enriquecer la card de 4 · yinyang en LA RECETA
old_yinyang_recipe = """<div class="n ok" id="ing4" data-to="recipe" style="border-color:#10b981;"><h4>4 · yinyang — OBJETIVO DINÁMICO DE FAED</h4>
<p style="color:#34d399;font-weight:bold;">★ ALCANZADO VÍA RECORRIDO DE FAED</p>
<p>• <b>Equilibrio Yin-Yang:</b> 86 negras / 86 blancas en el tablero 14×14 ✓✓✓</p>
<p>• <b>Celda Focal F:</b> Fila 7, Col 4 (única celda F del tablero de 196 casillas)</p>
<p style="color:#cbd5e1;font-size:0.9em;">El recorrido cardinal (R, L, U, D) guiado por $P_{98}$ converge en la casilla Yin-Yang para abrir <code>ct_cosmic.txt</code>.</p></div>"""

new_yinyang_recipe = """<div class="n ok" id="ing4" data-to="recipe" style="border-color:#10b981;border-left:4px solid #10b981;"><h4>4 · yinyang — OBJETIVO DINÁMICO DE FAED · <span style="font-size:0.8em;color:#10b981;">Exp 415–418</span></h4>
<p style="color:#34d399;font-weight:bold;">★ ALCANZADO VÍA RECORRIDO DE FAED SOBRE CELDA F</p>
<p><b>Ejecución y Mapeo:</b><br>
• <b>Equilibrio Yin-Yang:</b> 86 celdas negras y 86 blancas en el tablero Génesis de 14×14 (196 celdas totales: 86K, 86W, 11B, 13Y).<br>
• <b>Celda Focal F:</b> Ubicada en (fila 7, columna 4), índice 102 (casilla ajedrecística <code>e8</code> / <code>e7</code>), única celda 'F' de todo el tablero.<br>
• <b>Simulación del Camino de $P_{98}$:</b> Contiene 42 movimientos cardinales ($R, L, U, D$) con desplazamiento neto acumulado de $\Delta\text{Fila}=+2, \Delta\text{Col}=+20$. Para converger exactamente en la celda focal F (7, 4), el punto de inicio requerido es (5, 12).<br>
• <b>Auditoría en <code>ct_cosmic.txt</code>:</b> Se evaluaron 6,000 combinaciones de lecturas dinámicas sobre <code>O</code> y 55,296 variantes de balance neutro ($86 - 86 = 0 \to \text{"zero"}$) con 227 paddings estocásticos PKCS#7 (0 hits).<br>
<b>Ventaja:</b> Conecta el balance del tablero con la clave final para abrir <code>ct_cosmic.txt</code>.</p></div>"""

# Reemplazar bloques
if old_salphaseion_cards in text:
    text = text.replace(old_salphaseion_cards, new_salphaseion_cards)
    print("Cards de SalPhaseIon enriquecidas con experimentos y ventajas.")
else:
    # Buscar version actual
    marker_start = '<div class="band"><h3>SALPHASEION · los 6 bloques'
    marker_end = '</div></div>\n\n\n<div class="law" style="border-color:#38bdf8;'
    idx_s = text.find(marker_start)
    idx_e = text.find(marker_end)
    if idx_s != -1 and idx_e != -1:
        text = text[:idx_s] + new_salphaseion_cards + "\n\n" + text[idx_e + len('</div></div>\n\n'):]
        print("Cards de SalPhaseIon actualizadas mediante delimitadores de banda.")
    else:
        print(f"Error ubicando SalPhaseIon: {idx_s}, {idx_e}")

if old_yinyang_recipe in text:
    text = text.replace(old_yinyang_recipe, new_yinyang_recipe)
    print("Card 4 · yinyang en LA RECETA enriquecida con experimentos y ventajas.")
else:
    # Buscar por id="ing4"
    pos_ing4 = text.find('id="ing4"')
    if pos_ing4 != -1:
        start_div = text.rfind('<div class="n', 0, pos_ing4)
        end_div = text.find('</div>', pos_ing4)
        if start_div != -1 and end_div != -1:
            text = text[:start_div] + new_yinyang_recipe + text[end_div + len('</div>'):]
            print("Card 4 · yinyang actualizada mediante delimitador id=ing4.")

with open("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/MAPA_GSMG.html", "w", encoding="utf-8") as f:
    f.write(text)

print("Guardado MAPA_GSMG.html con éxito.")

