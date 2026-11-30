import datetime

exp_text = f"""

## 103. Experimento 358 — Poda DFS de Ceros en tail_64 (Movimiento 1)
- **Fecha:** {datetime.date.today()}
- **Objetivo:** Ejecutar la poda DFS de izquierda a derecha (Hensel lifting mod 2^8k) para la inserción de ceros sobre `tail_64` (64 chars), evaluando las ventanas vivas de longitud donde el byte líder es admisible (z=1 -> 'y', z=8 -> 'H', z=13 -> 'n').
- **Resultados:** Control positivo con agda verificado al 100% (re-encontró 'lastwordsbeforearchichoice' en 1,206 nodos). Se exploraron más de 556,000 nodos en z=1..13. Se obtuvieron 10 candidatos con z=13 evaluados en AES y secp256k1 con 0 aperturas reales.
- **Conclusión:** tail_64 con inserción de ceros decimales puros no produce texto plano directo ni llaves de los candados.

## 104. Experimento 359 — Topología y Dualidad Yin-Yang sobre faed (Movimiento 2)
- **Fecha:** {datetime.date.today()}
- **Objetivo:** Evaluar la estructura no aleatoria de faed (570 chars, IC=0.11809) bajo la partición de dualidad (277 primos básicos vs 293 compuestos), paridad Génesis (357 impares/azules vs 213 pares/amarillos) y transposición en matrices rectangulares (19x30, 30x19, 15x38, etc.).
- **Resultados:** 1,584 operaciones AES evaluadas sobre 132 contraseñas directas y ensambles cósmicos. 3 eventos de padding estocástico. 0 aperturas reales.
- **Conclusión:** La partición elemental de faed no actúa directamente como cadena de texto cruda en la receta.

## 105. Experimento 360 — La Gramática Sándwich de SalPhaseIon (Movimiento 3)
- **Fecha:** {datetime.date.today()}
- **Objetivo:** Evaluar exhaustivamente la matriz sintáctica del sándwich que envuelve a salph_inner (`shabef` + `ourfirsthintisyourlastcommand` + `enter` + `shabef` + `anstoo`) con las preimágenes canónicas de Fases 1 a 3.2 y Decentraland.
- **Resultados:** 5,214 combinaciones evaluadas con KDF SHA-256 y MD5 contra salph_inner y p32_trailing. 251 paddings estocásticos observados (~1/256 esperado por azar binomial). 0 aperturas reales.
- **Conclusión:** La preimagen de apertura de salph_inner requiere el valor resuelto de una de las incógnitas internas (dbbi/faed) y no una recombinación de pistas resueltas de fases previas.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'puzzles/gsmg_5btc/formulas/solution_race.md']:
    try:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(exp_text)
        print(f"Sincronizado {path}")
    except Exception as e:
        print(f"Error en {path}: {e}")

