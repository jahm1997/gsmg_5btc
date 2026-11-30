# actualizar_mapa_relaciones.py
with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html", "r", encoding="utf-8") as f:
    text = f.read()

# 1. Reemplazar tarjetas obsoletas de dbbi y faed
old_cards = """<div class="n open" id="dbbi" data-to="firma"><h4>dbbi — 91 = 7·13</h4>
<p class="no">SIN el <code>o</code> · χ² 40,2</p><p>61/91 letras-primo (67 %) · 3 unos en [17,45,89]</p>
<p class="hi"><span class="star">★</span> le faltan <b>~10 ceros</b>, no 3 — ver la banda de los ceros</p>
<p class="no">base 9 → 36,058 B · base 10 → 37,787 — <b>ninguno es entero</b></p></div>
<div class="n open" id="faed"><h4>faed — 570</h4>
<p class="no">SIN el <code>o</code></p>
<p><span class="star">★</span> suma = <b>3079</b>, primo · 104 primos ≤ 570 = 8·13</p>
<p class="no">el autor, 3 veces: "probablemente para OTRO PUZZLE"</p>
<p class="no">⚠ z=-1.18 confirmado 2ª vez, método independiente — texto-VIC MUERTO</p></div>"""

new_cards = """<div class="n open" id="dbbi" data-to="firma" style="border-color:#38bdf8;"><h4>dbbi — 91 = 7·13</h4>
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
<p class="hi"><span class="star">★</span> Delimitador constante: <code>ihhhffg</code> (9888667) + sub-bloque Q43</p></div>"""

if old_cards in text:
    text = text.replace(old_cards, new_cards)
    print("Tarjetas actualizadas correctamente.")
else:
    print("No se encontro coincidencia exacta para las tarjetas.")

# 2. Agregar panel de Relaciones entre Rutas 2019 vs 2022-2023 justo antes de la seccion ceros
relaciones_panel = """
<div class="law" style="border-color:#38bdf8;background:#0c1e38;margin-top:20px;margin-bottom:20px;">
<h3 style="color:#38bdf8;font-size:1.3em;">🗺️ ARQUITECTURA DE RELACIONES: RUTA 1 ORIGINAL (2019) vs RUTA 2 DE PISTAS (2022–2023)</h3>
<p style="font-size:1.05em;line-height:1.6;">
<b>El Principio de Inmutabilidad de 2019:</b> <code>ct_cosmic.txt</code> (1.328 bytes CT, salt <code>2d3f6fe06dc950e6</code>) y <code>ct_p32_trailing.txt</code> (80 bytes CT, salt <code>b45a5e3d827593ca</code>) fueron cifrados en abril de 2019 con AES-256-CBC. Sus contraseñas son <b>eternas e inmutables</b>.
</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:12px;">
  <div style="background:#0f172a;padding:14px;border-radius:8px;border-left:4px solid #10b981;">
    <h4 style="color:#10b981;margin-top:0;">RUTA 1: Vía Original de 2019 (Diseño Puro)</h4>
    <p style="font-size:0.92em;color:#cbd5e1;">
    <b>1. Tablero Génesis 14×14:</b> Esconde en 2019 las claves de inicio y fin (yellowblueprimes, matrixsumlist, yinyang 86/86).<br>
    <b>2. Fases 1 a 3.2:</b> Preguntas hacker/cripto resueltas con <code>hex(sha256(respuestas))</code>.<br>
    <b>3. Fase 3.2:</b> Bloque binario Beaufort EBCDIC (<code>THEMATRIXHASYOU</code>) + tablero VIC + texto M91 + Discurso del Arquitecto (<code>...ciaobellao</code>).<br>
    <b>4. Bloqueo 2019–2021:</b> La comunidad no logró resolver la directiva de ajedrez ni el VIC de Fase 3.2.
    </p>
  </div>
  <div style="background:#0f172a;padding:14px;border-radius:8px;border-left:4px solid #f59e0b;">
    <h4 style="color:#f59e0b;margin-top:0;">RUTA 2: El Desvío y las Pistas (2022–2023)</h4>
    <p style="font-size:0.92em;color:#cbd5e1;">
    <b>1. Bypass Decentraland (2022):</b> Galería en (-41, -17) con <code>HASHTHETEXT</code> que salta directo a SalPhaseIon (<code>gsmg.io/89727c59...</code>) para quienes no abrieron el VIC de Fase 3.2.<br>
    <b>2. Pistas Progresivas:</b> "Yellow has a number and so does Blue" (2020), "Zeroed out" (2020).<br>
    <b>3. Log #8446 (Febrero 2023):</b> El autor regala la receta en reversa: <code>yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang</code> ("its in front of your eyes", "very last step is a true giveaway").
    </p>
  </div>
</div>
<div style="background:#1e293b;padding:12px;border-radius:6px;margin-top:12px;border:1px dashed #64748b;">
  <b style="color:#38bdf8;">Conexión Crítica SalPhaseIon ↔ Fase 3.2:</b>
  <span style="color:#e2e8f0;font-size:0.95em;">
  • <b>agda / cfob:</b> Representan enteros directos ASCII con ceros mapeados a <code>o</code> (<code>lastwordsbeforearchichoice</code>, <code>thispassword</code>).<br>
  • <b>dbbi:</b> Contiene la directiva Vigenère de M91 (<code>youwon</code>, <code>desk</code>) que guía la salida hacia la terminal.<br>
  • <b>faed:</b> Es la codificación duodecimal de 89 tokens y 12 símbolos (<code>144, b = 12</code>) repetida 4 veces que suministra el valor dinámico de <code>yinyang</code>.
  </span>
</div>
</div>
"""

# Insertar relaciones_panel antes de <div class="law" id="ceros"
target_ceros = '<div class="law" id="ceros"'
if target_ceros in text:
    text = text.replace(target_ceros, relaciones_panel + "\n" + target_ceros)
    print("Panel de relaciones insertado con exito.")
else:
    print("No se encontro target_ceros.")

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html", "w", encoding="utf-8") as f:
    f.write(text)

print("Guardado MAPA_GSMG.html.")

