# Actualización de MAPA_GSMG.html con los Experimentos 441 y 442 (Auditoría Esteganográfica y Ajedrez p32)
import os

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
html_path = os.path.join(base_dir, "MAPA_GSMG.html")

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

old_meta = "jahm1997 · 2026-11-12 (Exp 440 · Auditoría Estricta F2/F4 bajo Strict Compliance)"
new_meta = "jahm1997 · 2026-11-12 (Exp 442 · Auditoría Esteganográfica de SalPhaseIon y Ajedrez p32)"
if old_meta in content:
    content = content.replace(old_meta, new_meta)

target_injection = """<!-- MODAL IDEAS Y EXPERIMENTOS -->"""

new_cards_html = """<div class="note" id="exp441_442" style="border:2px solid #06b6d4;background:#082026;margin-top:14px;box-shadow:0 0 15px rgba(6,182,212,0.25);">
<b style="color:#22d3ee;font-size:1.15em;">🔍 Auditoría Forense Esteganográfica y Ajedrez Tablero 14 (Exps 441 y 442)</b><br>
<span style="color:#67e8f9;font-size:0.9em;">2026-11-12 · Ejecución sistemática sin atajos de las dos vías abiertas: inspección LSB de graphic_salphaseion.png y acertijo 14x14 de p32_trailing.</span>
<p style="margin:6px 0 4px;font-size:0.95em;">
• <b>Exp 441 · Inspección Esteganográfica Forense de graphic_salphaseion.png (30 evaluaciones):</b> Se extrajeron y empaquetaron los planos de bits LSB en canales individuales (R, G, B), intercalado RGB horizontal y escaneo vertical por columnas sobre la imagen oficial (668x210 px). <b>Hallazgo métrico:</b> La entropía Shannon en todos los canales es extremadamente baja (&lt; 1.90 bits/byte) y la racha máxima de caracteres imprimibles es de 4 bytes, confirmando que la imagen utiliza una paleta indexada reducida (44 colores) sin canales LSB esteganográficos modulados en crudo. Las passphrases derivadas dieron <b>0 aperturas</b>.<br>
• <b>Exp 442 · Acertijo de Ajedrez Tablero 14x14 en p32_trailing (216 evaluaciones):</b> Se modeló la semántica geométrica de <i>"on a sad board but as wide as the first one seen"</i> (el tablero de Fase 1 mide exactamente 14x14 casillas). Se evaluaron las piezas del alfabeto VIC de 28 caracteres dividido en dos filas de 14 (<i>FUBCDORA...</i> = King y Queen), notaciones de posición FEN condensadas y frases del monólogo contra <code>p32_trailing</code> y <code>salph_inner</code> en formatos raw, sha256_hex y doble hash bajo <code>gsmg_oracle.py</code>. <b>Resultado: 0 aperturas reales</b>.
</p>
<p style="color:#a5f3fc;font-size:0.85em;margin-top:6px;"><b>Diagnóstico Concluyente:</b> Ambos frentes quedan cerrados con evidencia negativa fehaciente. La imagen de SalPhaseIon no oculta texto LSB, y las lecturas literales del acertijo de ajedrez en el tablero de 14 no abren <code>p32_trailing</code> de forma directa.</p>
</div>

"""

if target_injection in content and "exp441_442" not in content:
    content = content.replace(target_injection, new_cards_html + target_injection)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado con exps 441 y 442.")
else:
    print("Injection point not matched or already present")

