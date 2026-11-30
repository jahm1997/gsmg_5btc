#!/usr/bin/env python3
# -*- coding: utf-8 -*-
path = "puzzles/gsmg_5btc/MAPA_GSMG.html"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

old_block_start = '<div class="law" id="exp185_187"'
old_block_end = '★ <b>Estado:</b> Agotados los metadatos bibliográficos reales como cadenas de texto. Siguiente sub-paso: <b>Sub-Paso 5.2</b> (Astronomía estelar: clasificación espectral Morgan-Keenan O/B azules vs G/K amarillas, temperaturas estelares, e índice fotométrico $B - V$).</p>\n</div>'

idx_start = content.find(old_block_start)
idx_end = content.find(old_block_end)

if idx_start != -1 and idx_end != -1:
    idx_end += len(old_block_end)
    new_card = """<div class="law" id="exp185_187" style="border-color:#8b5cf6;background:#130826">
<h3 style="color:#a78bfa">🌌 Exps 185–187 · EL LIBRO 'COSMIC DUALITY' (TIME-LIFE 1991) Y ASTRONOMÍA ESTELAR (PUNTO 5 EN CURSO)</h3>
<p>Investigación exhaustiva del libro físico confirmado por el autor (<i>Cosmic Duality</i>, Time-Life Books 1991) y la física cósmica como 4.º ingrediente canónico (<code>yinyang</code>) en la Receta Cósmica sobre <code>ct_cosmic.txt</code> (1328B), <code>salph_inner</code> (80B) y <code>ct_p32_trailing.txt</code> (80B).</p>
<table>
<tr><td><b>Sub-Paso 5.1 (Exp 185)</b></td><td>Metadatos bibliográficos reales y verificados: ISBN-10 <code>0809465175</code>, ISBN-13 <code>9780809465170</code>, 146 páginas, signatura LoC (<code>BL65.C8 C67 1991</code>) y los 4 capítulos (<i>The Primal Division</i>, <i>Forces in the Balance</i>, <i>Dance of the Opposites</i>, <i>The Two Who Are One</i>) cruzados como <code>yinyang</code> con 13 formas de <code>yellowblueprimes</code>, <code>matrixsumlist</code> y <code>ciaobellao</code>.</td><td><b>235.692 descifrados</b> → 0 hits reales (833 paddings válidos, Control positivo visto ✔ [Ratio 1.00, Racha 57])</td></tr>
<tr><td><b>Sub-Paso 5.2 (Exp 186)</b></td><td>Astronomía estelar y física de la dualidad: clasificación espectral Harvard OBAFGKM (azul=B2, amarillo=G5/G2V), temperaturas Kelvin (5778 K del Sol), índice fotométrico de color $B - V$ (valores <code>0.65</code>, <code>-0.30</code>), sistemas binarios arquetípicos (Sirius A/B) y el primer verso del poema (<i>Roses are White but often Red</i>).</td><td><b>92.244 descifrados</b> → 0 hits reales (361 paddings válidos, Control positivo visto ✔ [Ratio 1.00, Racha 57])</td></tr>
<tr><td><b>TOTAL PARCIAL PUNTO 5</b></td><td><b>327.936 operaciones AES-256-CBC</b> evaluadas bajo oráculo multicapa riguroso.</td><td><b>0 hits reales · 2 de 2 controles positivos confirmados</b></td></tr>
</table>
<p class="hi">★ <b>Estado:</b> Agotados los parámetros estelares directos y la clasificación Harvard. Siguiente sub-paso: <b>Sub-Paso 5.3</b> (Dualidad galáctica de la portada de Time-Life: galaxias interactuantes, rotación horaria vs antihoraria y ensamble final de salvación cósmica).</p>
</div>"""
    content = content[:idx_start] + new_card + content[idx_end:]
    print("Tarjeta exp185_187 actualizada con Sub-Paso 5.2.")
else:
    print(f"ERROR: indices no encontrados idx_start={idx_start}, idx_end={idx_end}")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("MAPA_GSMG.html guardado exitosamente.")

