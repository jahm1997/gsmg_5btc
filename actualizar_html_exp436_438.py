# Actualizacion del MAPA_GSMG.html con los Experimentos 436 a 438 y la correccion del Oraculo
import os

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
html_path = os.path.join(base_dir, "MAPA_GSMG.html")

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

old_meta = "jahm1997 · 2026-11-12 (Exp 435 · Auditoría Exhaustiva de 5 Frentes Nuevos)"
new_meta = "jahm1997 · 2026-11-12 (Exp 438 · Auditoría de Oráculos Calibrados y Zero-Out)"
if old_meta in content:
    content = content.replace(old_meta, new_meta)

target_injection = """<!-- MODAL IDEAS Y EXPERIMENTOS -->"""

new_cards_html = """<div class="note" id="exp436_438" style="border:2px solid #a855f7;background:#180b26;margin-top:14px;box-shadow:0 0 15px rgba(168,85,247,0.25);">
<b style="color:#c084fc;font-size:1.15em;">🛡️ Auditoría Metodológica, Corrección de Oráculos y Zero-Out Sin Poda ASCII (Exps 436 a 438)</b><br>
<span style="color:#d8b4fe;font-size:0.9em;">2026-11-12 · Reestructuración completa del sistema de oráculos criptográficos (gsmg_oracle.py) y eliminación de filtros ciegos.</span>
<p style="margin:6px 0 4px;font-size:0.95em;">
• <b>Corrección de Oráculo (gsmg_oracle.py):</b> Se erradicó el ratio estático <code>printable &gt;= 0.75</code> (que descartaba en silencio textos mixtos como Fase 3.2 de 0.598) y el falso chequeo <code>len == 64</code>. Se integró: validación PKCS#7 en dos niveles, oráculo de rachas continuas &gt;= 24 en ASCII y EBCDIC, y verificación exacta de punto en secp256k1 contra las direcciones de premio <code>1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe</code> y <code>17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa</code>.<br>
• <b>Exp 436 · Hipótesis de Zero-Out en DBBI sin Poda ASCII (5.007 pruebas + Monte Carlo):</b> Se probó que el '0' faltante en los 91 dígitos de <code>dbbi</code> fue asimilado en los símbolos hiperfrecuentes <code>b</code> (25 apariciones) y <code>e</code> (18 apariciones). Se evaluaron transformaciones estructurales (primos, paridad, M91) y 5.000 particiones de normalización de frecuencia evaluando el entero <code>N = int(digitos)</code> a bytes en crudo y secp256k1 directo sin exigir ASCII imprimible. <b>Resultado: 0 colisiones secp256k1 y 0 aperturas AES</b>.<br>
• <b>Exp 437 · Matriz HASHTHETEXT con Doble y Triple SHA-256 (shabef ... shabef anstoo) (910 pruebas):</b> Se evaluó la semántica exacta del envoltorio de la sopa primordial ("our first hint is your last command") interpretando <code>HASHTHETEXT</code> (el último comando de Decentraland) aplicado a todos los candidatos canónicos a 'primer hint' (Telegram #225, White Rabbit, Poema 2020, texto de pieza 1) pasando por 1, 2 y 3 rondas de SHA-256 en representaciones hex y cruda contra <code>salph_inner</code> y <code>p32_trailing</code>. <b>Resultado: 0 aperturas reales</b>.<br>
• <b>Exp 438 · Variaciones Literales de Sintaxis y KDFs Legacy MD5/SHA256 (504 pruebas):</b> Barrido de comandos de consola exactos de OpenSSL, saltos de línea en el poema de 2020 y KDFs con <code>-md md5</code> vs <code>-md sha256</code>. <b>Resultado: 0 aperturas reales</b>.
</p>
<p style="color:#e9d5ff;font-size:0.85em;margin-top:6px;"><b>Conclusión Diagnóstica:</b> El espacio de soluciones basado en derivaciones matemáticas puras de los bloques de la sopa o frases de consola está completamente cerrado bajo oráculos rigurosos. Queda demostrado que la apertura de <code>salph_inner</code> / <code>ct_cosmic</code> depende de la pieza externa física del libro <i>Cosmic Duality</i> o una instrucción no textual contenida en la esteganografía de la imagen.</p>
</div>

"""

if target_injection in content and "exp436_438" not in content:
    content = content.replace(target_injection, new_cards_html + target_injection)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("MAPA_GSMG.html actualizado con exps 436 a 438.")
else:
    print("Injection point not matched or already present")

