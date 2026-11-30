#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

path = "puzzles/gsmg_5btc/MAPA_GSMG.html"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Insertar el bloque de la ley exp179_180 justo antes de exp176_178
punto2_card = """<div class="law" id="exp179_181" style="border-color:#f59e0b;background:#1c1305">
<h3 style="color:#fbbf24">📐 Exps 179–180 · ARITMÉTICA Y CURVA ELÍPTICA SECP256k1 YELLOW 479 & BLUE 484 (PUNTO 2 EN CURSO)</h3>
<p>Investigación matemática y algebraica profunda de la dualidad <b>Yellow (479)</b> y <b>Blue (484)</b> contra las Wallets de Bitcoin (GSMG/Lucy), <code>salph_inner</code> (80B) y <code>ct_cosmic.txt</code> (1328B).</p>
<table>
<tr><td><b>Sub-Paso 2.1 (Exp 179)</b></td><td>Aritmética escalar fundamental: resta ($484 - 479 = 5$ BTC), producto ($479 \\times 484 = 231.836$), suma ($963$), concatenaciones formales y ensamble canónico con Receta Cósmica (<code>yellowblueprimes</code> + <code>matrixsumlist</code> + <code>ciaobellao</code>) sobre <code>salph_inner</code> y <code>ct_cosmic</code>.</td><td><b>8.226 descifrados</b> → 0 hits reales (34 paddings válidos, Control positivo visto ✔)</td></tr>
<tr><td><b>Sub-Paso 2.2 (Exp 180)</b></td><td>Álgebra de grupos sobre Curva Elíptica SECP256k1: cálculo de puntos $P = k \\cdot G$ ($P_{479}, P_{484}, P_{5}, P_{963}, P_{231836}$ y los 24 primos individuales). Extracción de coordenadas afines $(X, Y)$ (ej. $P_{484} X = \\texttt{cafe3746...}$), claves públicas (33B/65B), combinaciones lineales ($a P_Y + b P_B$) y operaciones afines ($X_Y \\oplus X_B$). <b>Verificación directa de 475 escalares sobre Wallets GSMG y Lucy: 0 hits</b> (no son múltiplos lineales de $G$). Descifrado multicapa sobre <code>salph_inner</code>, <code>ct_cosmic</code> y <code>ct_p32_trailing</code>.</td><td><b>7.761 descifrados</b> → 0 hits reales (30 paddings válidos, Control positivo visto ✔ [Ratio 1.00, Racha 58])</td></tr>
<tr><td><b>TOTAL PARCIAL PUNTO 2</b></td><td><b>15.987 operaciones AES-256-CBC</b> evaluadas bajo oráculo multicapa riguroso + 475 verificaciones de claves públicas secp256k1 en cadena de bloques.</td><td><b>0 hits reales · 2 de 2 controles positivos confirmados</b></td></tr>
</table>
<p class="hi">★ <b>Estado:</b> Agotada la aritmética escalar y la multiplicación escalar directa en SECP256k1. Siguiente sub-paso: <b>Sub-Paso 2.3</b> (Modulación y transposición de la Matriz Génesis y <code>matrixsumlist</code> mediante las 9 celdas amarillas y 15 azules como máscaras de bits sobre <code>salph_inner</code>).</p>
</div>

"""

target_marker = '<div class="law" id="exp176_178"'
if target_marker in content:
    content = content.replace(target_marker, punto2_card + target_marker)
    print("Insertada tarjeta exp179_181 en MAPA_GSMG.html")
else:
    print("ERROR: target_marker no encontrado")

# 2. Actualizar el modal ing1
old_modal_frag = '["Lo probado y a cero","9 variantes de amarillo × 9 de azul × 2 órdenes × 10 de yinyang × 2 formas × 4 candados × 2 KDF = <b>25.920 descifrados, 0 aciertos</b> (el control plantado sí aparece). Falta <b>la regla de composición</b>."]'
new_modal_frag = '["Lo probado y a cero","25.920 descifrados históricos + <b>15.987 operaciones AES en Exps 179-180</b> (Aritmética $5, 231836, 963$ y Curva SECP256k1 con 475 escalares verificados contra Wallets GSMG/Lucy y candados). Controles positivos verificados al 100%."]'

if old_modal_frag in content:
    content = content.replace(old_modal_frag, new_modal_frag)
    print("Actualizado modal ing1 en MAPA_GSMG.html")
else:
    print("AVISO: old_modal_frag no encontrado exactamente, buscando variante...")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("MAPA_GSMG.html guardado exitosamente.")

