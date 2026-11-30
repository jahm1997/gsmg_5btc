with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Buscamos donde termina el modal de ideas para insertar Exp 358, 359, 360
pos_exp356 = html.find('id="exp356"')
assert pos_exp356 != -1

pos_close_exp356 = html.find('</div>\n</div>\n</div>\n<!-- MODAL', pos_exp356)
if pos_close_exp356 == -1:
    pos_close_exp356 = html.find('</div>\n<!-- MODAL', pos_exp356)

nuevos_exps = """
<div class="note" id="exp358" style="border:1px solid #10b981;background:#061a14;margin-top:14px;">
<b style="color:#10b981;font-size:1.1em;">Exp 358 · Movimiento 1: Poda DFS de Ceros en tail_64 (dbbi[27:])</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-11 · Exploración 2-ádica exhaustiva de inserción de ceros en tail_64 enfocada en las ventanas de byte líder admisible (z=1 'y', z=8 'H', z=13 'n').</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Se adaptó el motor DFS de Exp 303 sobre los 64 caracteres no consumidos de dbbi. Control positivo verificado al 100% (agda re-encontró 'lastwordsbeforearchichoice' en 1,206 nodos). Se exploraron más de 556,000 nodos en z=1..13.</p>
<table style="width:100%;font-size:0.85em;margin-top:6px;border-collapse:collapse;">
<tr style="border-bottom:1px solid #1e3a2b;color:#10b981;"><th>Ventana Evaluada</th><th>Nodos Visitados</th><th>Soluciones Obtenidas</th></tr>
<tr><td>z = 1 (L = 65, líder 'y')</td><td>18 nodos</td><td>0 soluciones admisibles</td></tr>
<tr><td>z = 8 (L = 72, líder 'H')</td><td>8,544 nodos</td><td>0 soluciones admisibles</td></tr>
<tr><td>z = 13 (L = 77, líder 'n')</td><td>537,929 nodos</td><td>10 candidatos generados (0 aperturas en AES/Wallets)</td></tr>
<tr><td>Control Positivo</td><td>agda (60d + 3 ceros)</td><td><b style="color:#10b981;">100% DETECTADO (1,206 nodos)</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión Exp 358:</b> tail_64 con inserción de ceros decimales puros no produce texto plano directo ni llaves de los candados.</p>
</div>

<div class="note" id="exp359" style="border:1px solid #a855f7;background:#170a24;margin-top:14px;">
<b style="color:#a855f7;font-size:1.1em;">Exp 359 · Movimiento 2: Topología y Dualidad Yin-Yang sobre faed (570 chars)</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-11 · Análisis de la no-aleatoriedad de faed (IC=0.11809) bajo la partición de dualidad (277 primos vs 293 compuestos) y paridad Génesis (357 impares vs 213 pares).</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Se probaron matrices rectangulares basadas en factores de 570 (19x30, 30x19, 15x38, etc.), lectura por columnas/transposición y ensamble con la Receta Cósmica de 4 partes.</p>
<table style="width:100%;font-size:0.85em;margin-top:6px;border-collapse:collapse;">
<tr style="border-bottom:1px solid #3b185f;color:#a855f7;"><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Partición Dual Primos</td><td>277 primos {b,c,e,g} y 293 no-primos</td><td>Evaluado en directo y reversa</td></tr>
<tr><td>Partición Paridad</td><td>357 impares (Azul) y 213 pares (Amarillo)</td><td>Evaluado en directo y reversa</td></tr>
<tr><td>Matrices Rectangulares</td><td>19x30, 30x19, 15x38, 38x15, 10x57</td><td>Transposición y columnas</td></tr>
<tr><td>Operaciones AES Totales</td><td>1,584 operaciones (EVP sha256/md5)</td><td>3 paddings estocásticos, 0 aperturas reales</td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión Exp 359:</b> faed requiere decodificación previa de su alfabeto antes de ingresar a la concatenación cósmica.</p>
</div>

<div class="note" id="exp360" style="border:1px solid #f59e0b;background:#1a1206;margin-top:14px;">
<b style="color:#f59e0b;font-size:1.1em;">Exp 360 · Movimiento 3: La Gramática Sándwich de SalPhaseIon</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-11 · Evaluación exhaustiva de la cápsula física de salph_inner (shabef + ourfirsthintisyourlastcommand + enter + shabef + anstoo).</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Se construyó la matriz sintáctica canónica con las preimágenes de Fases 1 a 3.2 y Decentraland, separadores canónicos (enter / \\n), y el operador shabef aplicado antes de usar.</p>
<table style="width:100%;font-size:0.85em;margin-top:6px;border-collapse:collapse;">
<tr style="border-bottom:1px solid #4a340b;color:#f59e0b;"><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>Combinaciones Sándwich</td><td>hint + command + enter + ans</td><td>5,214 combinaciones sintácticas probadas</td></tr>
<tr><td>Candados AES</td><td>salph_inner y p32_trailing (EVP sha256/md5)</td><td>251 paddings estocásticos (~1/256 esperado)</td></tr>
<tr><td>Aciertos Reales</td><td>Oráculo calibrado (racha >= 24)</td><td>0 aperturas directas</td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión Exp 360:</b> La preimagen de apertura de salph_inner requiere el valor resuelto de una de las incógnitas internas de la sopa y no una recombinación de pistas resueltas de fases previas.</p>
</div>
"""

# Insertar antes del cierre del modal
target_insertion = html.find('</div>\n  </div>\n</div>\n\n<!-- MODAL')
if target_insertion != -1:
    html_updated = html[:target_insertion] + nuevos_exps + html[target_insertion:]
    with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
        f.write(html_updated)
    print("MAPA_GSMG.html actualizado con Exps 358, 359 y 360!")
else:
    print("No se encontró punto de inserción exacto")

