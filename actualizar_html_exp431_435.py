# Actualizacion del MAPA_GSMG.html con los resultados formales de los Experimentos 431 a 435
import os

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
html_path = os.path.join(base_dir, "MAPA_GSMG.html")

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

# Actualizar el numero de experimentos en la cabecera
old_meta = "jahm1997 · 2026-11-11 (Exp 356 · Arquitectura 100% Ancho)"
new_meta = "jahm1997 · 2026-11-12 (Exp 435 · Auditoría Exhaustiva de 5 Frentes Nuevos)"
if old_meta in content:
    content = content.replace(old_meta, new_meta)

target_injection = """<!-- MODAL IDEAS Y EXPERIMENTOS -->"""

new_cards_html = """<div class="note" id="exp431_435" style="border:2px solid #38bdf8;background:#071c2b;margin-top:14px;box-shadow:0 0 15px rgba(56,189,248,0.25);">
<b style="color:#38bdf8;font-size:1.15em;">🔬 Batería Científica de 5 Frentes Inéditos (Exps 431 a 435)</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-12 · Ejecución sistemática sin atajos ni adivinanzas sobre los 5 frentes de hipótesis no testeados previamente.</span>
<p style="margin:6px 0 4px;font-size:0.95em;">
• <b>Exp 431 · Shabef = SHA-256 + Beaufort / KDFs Multi-Digest (2.124 ops AES):</b> Se evaluó la hipótesis léxica de que <code>shabef</code> represente el cifrado <i>Beaufort</i> (empleado en Fase 3.2 con <code>THEMATRIXHASYOU</code>) aplicado al hash SHA-256 o viceversa, junto a KDFs OpenSSL con digests <code>sha1</code>, <code>sha512</code> y <code>ripemd160</code>. Control positivo verificado al 100%. <b>Resultado: 0 aperturas reales</b>.<br>
• <b>Exp 432 · Sándwiches Bimodales de SalPhaseIon con enter (2.340 ops AES):</b> Se evaluó la arquitectura de doble SHA-256 con separación por <code>enter</code> (<code>\n</code> / token <code>abba2</code>) uniendo las pistas de inicio con las 2 respuestas alternativas que conducen a SalPhaseIon (Fase 3.2 y Decentraland), incluyendo cortes de 64 bytes crudos y XOR de digests. Control positivo verificado al 100%. <b>Resultado: 0 aperturas reales</b>.<br>
• <b>Exp 433 · Criptoanálisis Bacon Multi-Offset y Máscara XOR en FAED (396 ops AES):</b> Se evaluaron los 5 desfases de alineación (offsets 0..4) de bloques de 5 bits bajo 3 particiones binarias de <code>a..i</code> (vocales vs consonantes, primos vs compuestos y paridad), así como la máscara XOR repetida de los 104 bits de <code>abba1</code> sobre los 570 bits de <code>faed</code>. <b>Resultado: 0 aperturas reales</b>.<br>
• <b>Exp 434 · Acoplamiento a Nivel de Tokens DBBI (63) ↔ FAED (436) (30 ops AES):</b> Se modeló la interacción en el espacio colapsado de tokens (escapes <code>b,e</code> en dbbi y <code>g,i</code> en faed) mediante suma/resta modular mod 25, transposición columnar 63×7 y extracción de los 58 tokens residuales. <b>Resultado: 0 aperturas reales</b>.<br>
• <b>Exp 435 · Decodificación Directa de Nombres Objetivo en DBBI (75 ops AES):</b> Se evaluó formalmente si <code>dbbi</code> contiene mediante alguna regla de borrado/zeroed-out los 39 dígitos exactos del entero decimal de <code>yellowblueprimes</code> (o subnombres del puzzle). Se demostró matemáticamente que <code>yellowblueprimes</code> <b>no es subsecuencia</b> de los 91 dígitos de <code>dbbi</code> (LCS = 20, estadísticamente idéntico al azar nulo de 22.36). Asimismo, las reglas de supresión de primos/no-primos y 'a' como cero dieron <b>0 aperturas</b>.
</p>
<p style="color:#7dd3fc;font-size:0.85em;margin-top:6px;"><b>Conclusión Rigurosa:</b> Los 5 frentes quedan formalmente documentados, medidos y auditados. Demuestran que la estructura de SalPhaseIon no cede ante combinaciones lineales de sus nombres ni KDFs polialfabéticos directos, ratificando la solidez de los controles del proyecto.</p>
</div>

"""

if target_injection in content and "exp431_435" not in content:
    content = content.replace(target_injection, new_cards_html + target_injection)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado con exps 431 a 435.")
else:
    print("Injection point not matched or already present")

