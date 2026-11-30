#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

path = "puzzles/gsmg_5btc/MAPA_GSMG.html"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

old_block_start = '<div class="law" id="exp179_181"'
old_block_end = '★ <b>Estado:</b> Agotada la aritmética escalar y la multiplicación escalar directa en SECP256k1. Siguiente sub-paso: <b>Sub-Paso 2.3</b> (Modulación y transposición de la Matriz Génesis y <code>matrixsumlist</code> mediante las 9 celdas amarillas y 15 azules como máscaras de bits sobre <code>salph_inner</code>).</p>\n</div>'

idx_start = content.find(old_block_start)
idx_end = content.find(old_block_end)

if idx_start != -1 and idx_end != -1:
    idx_end += len(old_block_end)
    new_card = """<div class="law" id="exp179_181" style="border-color:#f59e0b;background:#1c1305">
<h3 style="color:#fbbf24">📐 Exps 179–181 · ARITMÉTICA, CURVA ELÍPTICA Y MODULACIÓN YELLOW 479 & BLUE 484 (PUNTO 2 CERRADO)</h3>
<p>Investigación matemática, algebraica y combinatorial profunda de la dualidad <b>Yellow (479)</b> y <b>Blue (484)</b> contra las Wallets de Bitcoin (GSMG/Lucy), <code>salph_inner</code> (80B) y <code>ct_cosmic.txt</code> (1328B).</p>
<table>
<tr><td><b>Sub-Paso 2.1 (Exp 179)</b></td><td>Aritmética escalar fundamental: resta ($484 - 479 = 5$ BTC), producto ($479 \\times 484 = 231.836$), suma ($963$), concatenaciones formales y ensamble canónico con Receta Cósmica (<code>yellowblueprimes</code> + <code>matrixsumlist</code> + <code>ciaobellao</code>) sobre <code>salph_inner</code> y <code>ct_cosmic</code>.</td><td><b>8.226 descifrados</b> → 0 hits reales (34 paddings válidos, Control positivo visto ✔)</td></tr>
<tr><td><b>Sub-Paso 2.2 (Exp 180)</b></td><td>Álgebra de grupos sobre Curva Elíptica SECP256k1: cálculo de puntos $P = k \\cdot G$ ($P_{479}, P_{484}, P_{5}, P_{963}, P_{231836}$ y los 24 primos individuales). Extracción de coordenadas afines $(X, Y)$ (ej. $P_{484} X = \\texttt{cafe3746...}$), claves públicas (33B/65B), combinaciones lineales ($a P_Y + b P_B$) y operaciones afines ($X_Y \\oplus X_B$). <b>Verificación directa de 475 escalares sobre Wallets GSMG y Lucy: 0 hits</b> (no son múltiplos lineales de $G$). Descifrado multicapa sobre <code>salph_inner</code>, <code>ct_cosmic</code> y <code>ct_p32_trailing</code>.</td><td><b>7.761 descifrados</b> → 0 hits reales (30 paddings válidos, Control positivo visto ✔ [Ratio 1.00, Racha 58])</td></tr>
<tr><td><b>Sub-Paso 2.3 (Exp 181)</b></td><td>Modulación y transposición combinatorial de la Matriz Génesis: máscaras binarias de 24 bits (<code>0xF73D92</code>, <code>0x08C26D</code>, <code>16199058</code>, <code>574061</code>), subcadenas filtradas de la semilla (<code>.thdplntd</code>, <code>gsmgio/eseeisae</code>), particiones de <code>dbbi</code> (<code>bhgfceeba</code>, <code>bbbbgaebhhffcci</code>), sumas de posiciones ($143/157$) y modulación de <code>matrixsumlist</code>. Ensamble con Receta Cósmica y <code>shabef</code>.</td><td><b>17.880 descifrados</b> → 0 hits reales (77 paddings válidos, Control positivo visto ✔ [Ratio 1.00, Racha 57])</td></tr>
<tr><td><b>TOTAL PUNTO 2</b></td><td><b>33.867 operaciones AES-256-CBC</b> evaluadas bajo oráculo multicapa riguroso + 475 verificaciones de claves públicas secp256k1 en cadena de bloques.</td><td><b>0 hits reales · 3 de 3 controles positivos confirmados</b></td></tr>
</table>
<p class="hi">★ <b>Conclusión deductora:</b> Ni la aritmética escalar pura, ni la multiplicación en SECP256k1, ni las máscaras de transposición de 24 bits de <code>yellowblueprimes</code> abren <code>salph_inner</code> o <code>ct_cosmic</code> de forma aislada. La Receta Cósmica requiere forzosamente el cuarto ingrediente (<code>yinyang</code>) custodiado dentro de <code>salph_inner</code>. <b>PUNTO 2 CERRADO Y ARCHIVADO AL 100%.</b></p>
</div>"""
    content = content[:idx_start] + new_card + content[idx_end:]
    print("Tarjeta exp179_181 actualizada exitosamente a CERRADO.")
else:
    print(f"ERROR: indices no encontrados idx_start={idx_start}, idx_end={idx_end}")

# Actualizar el modal ing1
old_m = "<b>15.987 operaciones AES en Exps 179-180</b>"
new_m = "<b>33.867 operaciones AES en Exps 179-181 (Punto 2 Cerrado)</b>"
if old_m in content:
    content = content.replace(old_m, new_m)
    print("Modal ing1 actualizado.")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("MAPA_GSMG.html guardado exitosamente.")

