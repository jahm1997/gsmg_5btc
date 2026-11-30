import datetime

exp_text = f"""

## 100. Experimento 355 — Reparación Canónica de dbbi (bg ➔ gb) y Oráculo Multicapa
- **Fecha:** {datetime.date.today()}
- **Objetivo:** Auditar y re-ejecutar el espacio de los 17 scripts históricos donde las posiciones 12 y 13 de dbbi estaban invertidas (`bg` vs `gb`), evaluando la puerta {{1, 4, 21}} (Zeroed Out), primos básicos {{2,3,5,7}} y oráculo calibrado.
- **Resultados:** 57 candidatos evaluados en 984 operaciones criptográficas (EVP sha256/md5 contra salph_inner, p32_trailing, cosmic, clave cruda 32B y SECP256k1 en WIF comprimido/no comprimido). Se observaron 3 paddings estocásticos (~3.8 esperado por azar). 0 aperturas reales en candados; 0 colisiones con wallets Half o Lucy. Controles positivos (cfob ➔ "thispassword" y hash160) 100% verificados.
- **Conclusión:** Se subsana el defecto de transcripción histórico. dbbi canónico suelto o bajo manipulaciones de ceros/primos básicos no es la clave privada ni la contraseña directa de los candados.

## 101. Experimento 356 — tail_64 (dbbi[27:]), Inversión en Reversa y Prime Basics (Movimiento P)
- **Fecha:** {datetime.date.today()}
- **Objetivo:** Evaluar la cola pura no consumida de dbbi tras la biyección de VIC + youwon (`tail_64`, 64 caracteres a..i) como bloque independiente, su lectura en reversa ("Ready Player One / return to source codes"), diseminación de 43 caracteres primos básicos {{b,c,e,g}} y supresión de 'c' (DEL 'c') para alinear a 63 chars (igual que agda).
- **Resultados:** 52 variantes evaluadas en 852 operaciones criptográficas. 10 paddings estocásticos observados. 0 aciertos reales en candados o wallets. Control positivo (agda ➔ "lastwordsbeforearchichoice") 100% verificado.
- **Conclusión:** tail_64 no actúa como bloque suelto o clave cruda. Se constata la ausencia total de la letra 'o' (cero) en dbbi y faed, frente a agda (3) y cfob (7).

## 102. Experimento 357 — faed como yinyang, Reversa y Ensamble de la Receta Cósmica (Movimiento Q)
- **Fecha:** {datetime.date.today()}
- **Objetivo:** Evaluar faed (570 caracteres) como el cuarto ingrediente (yinyang) en directo y en reversa, reemplazo/supresión de 'c', subbloques de 190 (3x190), y ensamble directo de la Receta Cósmica (yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + faed).
- **Resultados:** 198 combinaciones evaluadas en 2,376 operaciones AES con oráculo calibrado (racha >= 24). 13 paddings estocásticos observados (~9.2 esperado por azar). 0 aperturas reales.
- **Conclusión:** faed requiere decodificación previa de su alfabeto antes de ingresar a la concatenación cósmica.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'puzzles/gsmg_5btc/formulas/solution_race.md']:
    try:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(exp_text)
        print(f"Sincronizado {path}")
    except Exception as e:
        print(f"Error en {path}: {e}")

