import os

mapa_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(mapa_path, "r", encoding="utf-8") as f:
    content = f.read()

target = "<b>Conclusión de Movimiento E:</b> Queda refutada la hipótesis de que los candados reales estuvieran cifrados con OpenSSL <code>-pbkdf2</code> estándar sobre las 35 contraseñas clave del corpus. La derivación empleada por el autor se mantiene estrictamente en el estándar clásico <code>EVP_BytesToKey</code> (OpenSSL tradicional sin -pbkdf2).</p>\n</div>\n</div>"

card_exp346 = """<b>Conclusión de Movimiento E:</b> Queda refutada la hipótesis de que los candados reales estuvieran cifrados con OpenSSL <code>-pbkdf2</code> estándar sobre las 35 contraseñas clave del corpus. La derivación empleada por el autor se mantiene estrictamente en el estándar clásico <code>EVP_BytesToKey</code> (OpenSSL tradicional sin -pbkdf2).</p>
</div>
</div>

<div class="c" id="exp346" style="border-color:#f59e0b;background:rgba(245,158,11,0.05);margin-top:20px;">
<div class="h"><span class="tag" style="background:#f59e0b;color:#000;">MOVIMIENTO F CERRADO</span> Exp 346 — Anatomía de SalPhaseIon, abba2='enter', shabef y anstoo</div>
<div class="p">
<p><b>Descubrimiento Certificado y Verificación:</b> Se demostró matemáticamente que el bloque <code>abba2</code> (40 bits de 'a' y 'b') decodifica a <code>enter</code> (<code>0x656e746572</code>). En la sopa cruda, <code>abba2</code> separa físicamente a <code>p1</code> (64 caracteres Base64) y <code>p2</code> (64 caracteres Base64), reproduciendo con exactitud el salto de línea <code>\\n</code> insertado cada 64 caracteres por <code>openssl enc -a</code>. Se evaluó la hipótesis de que <code>p1</code> fuera un bloque independiente de 32 bytes (en modo NOPAD y CBC con padding), así como 400 combinaciones de las frases perimetrales <code>shabef ourfirsthintisyourlastcommand</code> (cruzando primeros hints con <i>enter</i>) y <code>shabef anstoo</code> (respuestas acumuladas).</p>
<table>
<tr><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Bloque p1 aislado (NOPAD)</td><td>Evaluación de 32 bytes directos como escalar SECP256k1</td><td>0 claves concordantes con Half (<code>1GSMG...</code>) o Lucy (<code>17ucy...</code>)</td></tr>
<tr><td>Combinaciones 'first hint' &times; 'last command'</td><td>Cruces con <i>enter</i>, <i>\\n</i>, <i>shabef</i> y hash individual</td><td>0 claves hacia las direcciones del premio</td></tr>
<tr><td>Acumulación 'anstoo'</td><td>Respuestas de Fases 1 a 3.2 y monólogo unidas por <i>enter</i></td><td>0 textos planos legibles</td></tr>
<tr><td>Control Positivo Plantado</td><td><code>CONTROL_POSITIVO_EXP346</code></td><td><b style="color:#10b981;">100% DETECTADO Y VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión de Movimiento F:</b> Queda zanjado el enigma de la partición de <code>salph_inner</code>: <code>p1</code> y <code>p2</code> no son dos criptogramas independientes, sino las dos líneas canónicas de un único flujo OpenSSL Base64 de 80 bytes de CT. Las frases perimetrales <i>shabef</i> describen la arquitectura del reto pero no constituyen contraseñas lineales simples por sí solas.</p>
</div>
</div>"""

if target in content:
    content = content.replace(target, card_exp346, 1)
    with open(mapa_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: MAPA_GSMG.html actualizado para Exp 346.")
else:
    print("ERROR: Target no encontrado.")

