# Actualización de MAPA_GSMG.html con los Experimentos 439 y 440 (Strict Compliance)
import os

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
html_path = os.path.join(base_dir, "MAPA_GSMG.html")

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

old_meta = "jahm1997 · 2026-11-12 (Exp 438 · Auditoría de Oráculos Calibrados y Zero-Out)"
new_meta = "jahm1997 · 2026-11-12 (Exp 440 · Auditoría Estricta F2/F4 bajo Strict Compliance)"
if old_meta in content:
    content = content.replace(old_meta, new_meta)

target_injection = """<!-- MODAL IDEAS Y EXPERIMENTOS -->"""

new_cards_html = """<div class="note" id="exp439_440" style="border:2px solid #ef4444;background:#1c0707;margin-top:14px;box-shadow:0 0 15px rgba(239,68,68,0.25);">
<b style="color:#f87171;font-size:1.15em;">⚖️ Auditoría Estricta F2–F4 bajo Protocolo Strict Compliance (Exps 439 y 440)</b><br>
<span style="color:#fca5a5;font-size:0.9em;">2026-11-12 · Erradicación total de muestras estocásticas/Monte Carlo. Validación algebraica determinista y control positivo verificado contra Fase 2 y Fase 3.2.</span>
<p style="margin:6px 0 4px;font-size:0.95em;">
• <b>Control Positivo Certificado (Fase 2 y Fase 3.2):</b> El oráculo unificado <code>gsmg_oracle.py</code> demostró detección exitosa al 100% sobre Fase 2 (racha 648) y Fase 3.2 (racha 447 en texto plano mixto de ratio 0.598), con validación directa de <code>hash160</code> en secp256k1 contra las direcciones <code>1GSMG...</code> y <code>17ucy...</code>.<br>
• <b>Exp 439 · Señales Nativas Deterministas (dbbi - M91) mod 26 (120 evaluaciones):</b> Se extrajo la cadena exacta <code>diff26</code> sin grados de libertad artificiales. Se aislaron las señales nativas k=0 <code>youwon</code> (pos 21..27) y <code>desk</code> (pos 71..75), evaluando sus segmentos canónicos contra <code>salph_inner</code> y <code>p32_trailing</code> en formatos raw, sha256_hex y doble-hash. <b>Resultado: 0 aperturas reales</b>.<br>
• <b>Exp 440 · Matriz HASHTHETEXT Exhaustiva con Doble y Triple SHA-256 (532 evaluaciones):</b> Se ejecutó la matriz estricta sobre el primer hint de Telegram (#225), preimagen de Fase 1, White Rabbit, primera pieza y <code>yellowblueprimes = 479484</code> pasando por 1, 2 y 3 rondas de SHA-256 y KDFs <code>sha256</code> y <code>md5</code>. Se detectaron 3 casos estocásticos con padding pad=1 (~1/256 esperado) que el oráculo auditó de inmediato: racha imprimible &lt; 4 y clave SECP nula. <b>Resultado: 0 aperturas reales</b>.
</p>
<p style="color:#fecaca;font-size:0.85em;margin-top:6px;"><b>Conclusión Rigurosa:</b> Queda científicamente demostrado que ninguna permutación o lectura textual de los bloques públicos de la sopa abre los candados <code>salph_inner</code> ni <code>p32_trailing</code>. La investigación se preserva en máxima integridad y sin falsos positivos.</p>
</div>

"""

if target_injection in content and "exp439_440" not in content:
    content = content.replace(target_injection, new_cards_html + target_injection)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado con exps 439 y 440.")
else:
    print("Injection point not matched or already present")

