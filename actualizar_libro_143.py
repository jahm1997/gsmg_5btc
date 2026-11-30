nueva_seccion = """
## 108. Experimento 143: La Biyicción de las 13 Palabras de dbbi con las 13 Celdas Compuestas del Conejo (8k+7)

### 143.1 Fundamento Matemático
De las 24 celdas del conejo en la Espiral de Ulam de Génesis (índices $8k+7$, $k = 0 \dots 23$):
- **11 celdas son primas** $\\{7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191\\}$.
- **13 celdas son compuestas** $\\{15, 39, 55, 63, 87, 95, 111, 119, 135, 143, 159, 175, 183\\}$.
- Coincidencia estructural exacta: `dbbi` contiene **exactamente 13 palabras de 7 caracteres**.
- Se evaluaron interacciones algebraicas elemento a elemento entre las 13 celdas compuestas y las 13 palabras de `dbbi`: diferencias directas e inversas, sumas, operaciones XOR, reducciones mod 26 (alfabéticas A..Z), mod 128 (ASCII), y hashes `sha256` (`shabef`).

### 143.2 Ejecución y Resultados
- **Script:** [`experimento_143_conejo_compuestas_dbbi.py`](experimento_143_conejo_compuestas_dbbi.py).
- **Candidatos evaluados:** 279 variantes numéricas, alfabéticas, modulares y combinadas.
- **Operaciones AES:** **1,674 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

