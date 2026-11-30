#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"

with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Insertar sección dedicada a Exp 176-178 antes de <div class="law" id="exp173_175"
target_marker = '<div class="law" id="exp173_175"'
new_section = '''<div class="law" id="exp176_178" style="border-color:#ec4899;background:#1a0511">
<h3 style="color:#f472b6">⚡ Exps 176–178 · ESTRUCTURA DUAL shabef [A] … [B] anstoo EN salph_inner (PUNTO 1 CERRADO)</h3>
<p>Se ejecutó la batería exhaustiva acordada sobre el baúl de 80 bytes de SalPhaseIon (<code>ct_salphaseion.txt</code>, salt <code>3ab585348552415d</code>), evaluando la simetría <code>shabef ourfirsthintisyourlastcommand … shabef anstoo</code>.</p>
<table>
<tr><td><b>Sub-Paso 1.1 (Exp 176)</b></td><td>Comando terminal de llegada (<code>HASHTHETEXT</code>) + Salida URL SalPhaseIon (<code>89727c59…</code>) bajo <code>shabef</code></td><td><b>1.362 descifrados</b> → 0 hits (Control positivo visto ✔)</td></tr>
<tr><td><b>Sub-Paso 1.2 (Exp 177)</b></td><td>Primeras pistas del autor (<code>follow the white rabbit</code>, <code>the seed is planted</code>, etc.) cruzadas con el comando <code>enter</code> (token abba2)</td><td><b>6.388 descifrados</b> → 0 hits (Control positivo visto ✔)</td></tr>
<tr><td><b>Sub-Paso 1.3 (Exp 178)</b></td><td>Comando OpenSSL real de la Fase 3.2 y las salidas <code>ans</code> del Arquitecto (<code>returntothesourcecodes</code>, <code>ciaobellao</code>, M91)</td><td><b>4.214 descifrados</b> → 0 hits (Control positivo visto ✔)</td></tr>
<tr><td><b>TOTAL PUNTO 1</b></td><td><b>11.964 operaciones AES-256-CBC</b> evaluadas bajo oráculo multicapa (claves SECP256k1 de 32B, WIF, Hex, texto de salvación y anidados)</td><td><b>0 hits reales · 3 de 3 controles positivos confirmados</b></td></tr>
</table>
<p class="hi">★ <b>Conclusión deductora:</b> La estructura <code>shabef</code> no es una concatenación de comandos de terminal de fases previas ni texto libre. La apertura de <code>salph_inner</code> depende de la interacción interna de los datos propios de SalPhaseIon.</p>
</div>

'''

if target_marker in content:
    content = content.replace(target_marker, new_section + target_marker, 1)
    print("Section exp176_178 inserted successfully.")
else:
    print("Error: target_marker not found.")

# 2. Actualizar el panel_data para salph
salph_panel_old = r'salph:\{t:"ct_salphaseion / salph_inner",s:"Abierto · derivado · transcripción verificada byte a byte",c:\['
salph_panel_new = '''salph:{t:"ct_salphaseion / salph_inner — AUDITADO",s:"Auditado exhaustivo · Exps 176-178: 11.964 ops con oráculo multicapa",c:[
 ["Auditoría Punto 1 (2026-11-11)","Exps 176, 177 y 178 evaluaron <b>11.964 operaciones AES</b> sobre la estructura dual <code>shabef [A] ... [B] anstoo</code> con 3 controles positivos verificados."],
 ["Sub-Pasos 1.1, 1.2 y 1.3","HASHTHETEXT + URL hash, primeras pistas (follow the white rabbit, theseedisplanted) + token enter, y comando de Fase 3.2 → <b>0 hits</b>."],
'''
content, count_panel = re.subn(salph_panel_old, salph_panel_new, content, count=1)
print(f"Panel salph updated: {count_panel}")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("[✓] MAPA_GSMG.html actualizado y sincronizado con Punto 1.")

