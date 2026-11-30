#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Actualizar el nodo p32
p32_old_pattern = r'<div class="n open" id="p32"><h4>ct_p32_trailing</h4>.*?</div>'
p32_new_node = '''<div class="n ret" id="p32"><h4>ct_p32_trailing — CERRADO</h4><p>80 B · salt <code>b45a5e3d827593ca</code></p>
<p class="hi">✅ <b>Pieza del autor verificada</b> (en <code>ct_phase32.txt</code>)</p>
<p class="no"><b>Exps 173-175 (Punto 3): 5.348 descifrados</b> con oráculo multicapa (claves SECP256k1 de 32B, WIF, Hex, texto y ajedrez en tablero 14) → <b>0 hits</b> (3 controles positivos vistos). Cerrado.</p></div>'''

content, count1 = re.subn(p32_old_pattern, p32_new_node, content, count=1, flags=re.DOTALL)
print(f"Node p32 updated: {count1}")

# 2. Insertar sección dedicada a Exp 173-175 antes de <div class="band"><h3>ERRORES YA COMETIDOS
target_marker = '<div class="band"><h3>ERRORES YA COMETIDOS'
new_section = '''<div class="law" id="exp173_175" style="border-color:#38bdf8;background:#04131c">
<h3 style="color:#7dd3fc">🛡️ Exps 173–175 · AUDITORÍA FORENSE Y COMBATE DE ct_p32_trailing (PUNTO 3 CERRADO)</h3>
<p>Se ejecutó la batería exhaustiva acordada sobre el candado de 80 bytes de la Fase 3.2 (salt <code>b45a5e3d827593ca</code>), bajo la hipótesis de que su plano de 64B contiene <b>dos claves privadas SECP256k1 de 32 bytes (Half y Better Half)</b> como declara M91.</p>
<table>
<tr><td><b>Sub-Paso 3.1 (Exp 173)</b></td><td>Respuestas canónicas de Fase 3.2 (los dos espacios de Matrix <code>why</code> y <code>thematrixhasyou</code>, <code>ciaobellao</code>, pistas técnicas y M91)</td><td><b>1.780 descifrados</b> → 0 hits (Control positivo visto ✔)</td></tr>
<tr><td><b>Sub-Paso 3.2 (Exp 174)</b></td><td>Puente con Decentraland (instrucción de audio <code>HASHTHETEXT</code>, hash de URL SalPhaseIon <code>89727c59…</code>, texto de imagen Génesis)</td><td><b>870 descifrados</b> → 0 hits (Control positivo visto ✔)</td></tr>
<tr><td><b>Sub-Paso 3.3 (Exp 175)</b></td><td>Ajedrez y geometría en tablero de 14 columnas (Rey <code>fubcd</code>, Dama <code>oracle</code>, Caballos en "L", Alfiles en diagonal amarilla, Torres en rectas, casillas ancla)</td><td><b>2.698 descifrados</b> → 0 hits (Control positivo visto ✔)</td></tr>
<tr><td><b>TOTAL PUNTO 3</b></td><td><b>5.348 operaciones AES-256-CBC</b> evaluadas bajo oráculo multicapa (claves SECP256k1, WIF, Hex, texto y contenedores)</td><td><b>0 hits reales · 3 de 3 controles positivos confirmados</b></td></tr>
</table>
<p class="hi">★ <b>Conclusión deductora:</b> <code>ct_p32_trailing.txt</code> resiste tanto las respuestas directas de la Fase 3.2 como la geometría del ajedrez en 14 columnas. Queda archivado y formalmente cerrado; el cuello de botella activo del puzzle avanza en SalPhaseIon.</p>
</div>

'''

if target_marker in content:
    content = content.replace(target_marker, new_section + target_marker, 1)
    print("Section exp173_175 inserted successfully.")
else:
    print("Error: target_marker not found.")

# 3. Actualizar panel_data para p32
p32_panel_old = r'p32:\{t:"ct_p32_trailing",s:"Abierto · el peor respaldado · último de la lista",c:\['
p32_panel_new = '''p32:{t:"ct_p32_trailing — CERRADO",s:"Cerrado exhaustivo · Exps 173-175: 5.348 ops con oráculo multicapa",c:[
 ["Auditoría Punto 3 (2026-11-11)","Exps 173, 174 y 175 evaluaron <b>5.348 operaciones AES</b> con oráculo multicapa (claves SECP256k1 de 32B, WIF, Hex, texto) y 3 controles positivos verificados."],
 ["Sub-Pasos 3.1, 3.2 y 3.3","Respuestas de Matrix (why, thematrixhasyou, ciaobellao), puente Decentraland (HASHTHETEXT, 89727c59...), y ajedrez en tablero de 14 (Rey fubcd, Dama oracle, caballos L, diagonales) → <b>0 hits</b>."],
'''
content, count2 = re.subn(p32_panel_old, p32_panel_new, content, count=1)
print(f"Panel p32 updated: {count2}")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("[✓] MAPA_GSMG.html actualizado y sincronizado.")

