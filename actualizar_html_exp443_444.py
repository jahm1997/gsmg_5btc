# Actualización de MAPA_GSMG.html con los Experimentos 443 y 444
import os

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
html_path = os.path.join(base_dir, "MAPA_GSMG.html")

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

old_meta = "jahm1997 · 2026-11-12 (Exp 442 · Auditoría Esteganográfica de SalPhaseIon y Ajedrez p32)"
new_meta = "jahm1997 · 2026-11-12 (Exp 444 · FEN 14x14 Acumulativo e Interior de Cosmic Duality)"
if old_meta in content:
    content = content.replace(old_meta, new_meta)

target_injection = """<!-- MODAL IDEAS Y EXPERIMENTOS -->"""

new_cards_html = """<div class="note" id="exp443_444" style="border:2px solid #eab308;background:#1a1503;margin-top:14px;box-shadow:0 0 15px rgba(234,179,8,0.25);">
<b style="color:#fde047;font-size:1.15em;">♟️ FEN 14x14 Acumulativo de Fase 3 y Estructura Interior de Cosmic Duality (Exps 443 y 444)</b><br>
<span style="color:#fef08a;font-size:0.9em;">2026-11-12 · Ejecución rigurosa de las dos hipótesis de diseño de autor: proyección de ajedrez sobre el tablero Génesis (Ruta 1) e interior del libro Cosmic Duality (Ruta 2).</span>
<p style="margin:6px 0 4px;font-size:0.95em;">
• <b>Exp 443 · Modelado FEN 14x14 y Ley de Acumulación para p32_trailing (7.056 evaluaciones):</b> Se generaron las notaciones FEN del tablero Génesis 14x14 (<i>"as wide as the first one seen"</i>) condensando las 24 piezas de color (Blue, Yellow) y la casilla ancla <code>#FEFEFE</code> (White King), combinadas con sufijos de turno (<code>b - - 0 1</code>, etc.) y la acumulación canónica de Fase 3 y 3.2 (<code>F32 + ciao</code>, <code>M91</code>, <code>THEPRIVATEKEYSBELONG...</code>, <code>causality</code>). Se evaluaron contra <code>ct_p32_trailing.txt</code> y <code>salph_inner</code> en 4 formatos criptográficos bajo <code>gsmg_oracle.py</code>. Se auditaron 24 eventos estocásticos de padding (~24/256 esperado) con racha &lt; 4 y claves SECP nulas. <b>Resultado: 0 aperturas reales</b>.<br>
• <b>Exp 444 · Interior y Capítulos del Libro Cosmic Duality (Time-Life, 1991) (416 evaluaciones):</b> Mediante metadatos e índices bibliográficos de Archive.org y bibliotecas históricas se recuperó la estructura interior del libro confirmado por el autor: el ensayo introductorio <i>"The Unity of Opposites"</i> (que analiza la dualidad cósmica y el Taijitu/Yin-Yang) y los 4 capítulos (<i>"Dualities As Old As Time"</i>, <i>"The Battle of the Sexes"</i>, <i>"In the Grasp of Ageless Evil"</i>, <i>"The Triumph of Good"</i>). Se evaluaron integrados como el 4° ingrediente de la Receta Cósmica (<code>479484 + 610876... + ciaobellao + [capítulo]</code>) y como claves individuales sobre <code>salph_inner</code> y <code>ct_p32_trailing</code>. <b>Resultado: 0 aperturas reales</b>.
</p>
<p style="color:#fef9c3;font-size:0.85em;margin-top:6px;"><b>Conclusión Diagnóstica:</b> Las notaciones de ajedrez del tablero 14x14 y los títulos canónicos de los capítulos del libro no abren directamente los candados. Queda confirmado que para la Receta Cósmica el valor exacto de <code>yinyang</code> no es un título de capítulo, sino un dato numérico o textual específico que vive dentro del texto de dicho ensayo o tras descifrar <code>salph_inner</code>.</p>
</div>

"""

if target_injection in content and "exp443_444" not in content:
    content = content.replace(target_injection, new_cards_html + target_injection)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado con exps 443 y 444.")
else:
    print("Injection point not matched or already present")

