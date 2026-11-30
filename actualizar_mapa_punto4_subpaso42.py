#!/usr/bin/env python3
# -*- coding: utf-8 -*-
path = "puzzles/gsmg_5btc/MAPA_GSMG.html"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

old_block_start = '<div class="law" id="exp182_184"'
old_block_end = '★ <b>Estado:</b> Agotada la interacción modular directa de los 6 bloques y el residuo de 24. Siguiente sub-paso: <b>Sub-Paso 4.2</b> (Cruce del residuo de 24 caracteres con <code>abba1</code> [104 chars] y los 24 primos para derivar la clave de <code>salph_inner</code>).</p>\n</div>'

idx_start = content.find(old_block_start)
idx_end = content.find(old_block_end)

if idx_start != -1 and idx_end != -1:
    idx_end += len(old_block_end)
    new_card = """<div class="law" id="exp182_184" style="border-color:#10b981;background:#031c12">
<h3 style="color:#34d399">🧩 Exps 182–184 · ACOPLAMIENTO MODULAR 570 = 6 × 91 + 24 (faed SOBRE dbbi) (PUNTO 4 EN CURSO)</h3>
<p>Investigación matemática de la partición dimensional en la sopa de SalPhaseIon: <code>faed</code> (570 caracteres, alfabeto <code>a..i</code>) actuando sobre <code>dbbi</code> (91 caracteres) y el residuo de 24 caracteres ($\pi(91) = 24$) sobre <code>salph_inner</code>, <code>ct_cosmic.txt</code> y <code>ct_p32_trailing.txt</code>.</p>
<table>
<tr><td><b>Sub-Paso 4.1 (Exp 182)</b></td><td>Mapeo de los 6 bloques de 91 caracteres de <code>faed</code> sobre <code>dbbi</code>: sumas acumuladas mod 9, transformaciones mod 26 (Vigenère/Beaufort) e interacción del residuo de 24 caracteres (<code>tail24</code> / <code>head24</code>) contra las 24 posiciones primas de <code>dbbi</code>. Ensamble con Receta Cósmica (<code>matrixsumlist</code> + <code>ciaobellao</code>) y prefijos de <code>salph_inner</code>.</td><td><b>6.345 descifrados</b> → 0 hits reales (23 paddings válidos, Control positivo visto ✔ [Ratio 1.00, Racha 57])</td></tr>
<tr><td><b>Sub-Paso 4.2 (Exp 183)</b></td><td>Cruce del residuo de 24 caracteres (<code>tail24</code> = <code>ibibbibdcbahaidhfahiihic</code>) con <code>abba1</code> (decodificado a <code>matrixsumlist</code> / <code>6108766549978798108108736759668</code>), <code>abba2</code> (decodificado a <code>enter</code>) y la directriz <code>shabef</code> contra <code>salph_inner</code> y <code>ct_cosmic</code>.</td><td><b>9.333 descifrados</b> → 0 hits reales (24 paddings válidos, Control positivo visto ✔ [Ratio 1.00, Racha 57])</td></tr>
<tr><td><b>TOTAL PARCIAL PUNTO 4</b></td><td><b>15.678 operaciones AES-256-CBC</b> evaluadas bajo oráculo multicapa riguroso.</td><td><b>0 hits reales · 2 de 2 controles positivos confirmados</b></td></tr>
</table>
<p class="hi">★ <b>Estado:</b> Agotados los cruces directos del residuo de 24 caracteres con <code>abba1</code> y <code>abba2</code>. Siguiente sub-paso: <b>Sub-Paso 4.3</b> (Descompresión de <code>faed</code> como matriz de sustitución poligráfica y permutación general sobre los bloques `agda`, `cfob` y la sopa completa).</p>
</div>"""
    content = content[:idx_start] + new_card + content[idx_end:]
    print("Tarjeta exp182_184 actualizada con Sub-Paso 4.2.")
else:
    print(f"ERROR: indices no encontrados idx_start={idx_start}, idx_end={idx_end}")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("MAPA_GSMG.html guardado exitosamente.")

