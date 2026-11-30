nueva_seccion = """
## 109. Experimento 144: Decodificación Polybius y Bifid de dbbi mediante la Matriz 5x5 de faed

### 144.1 Fundamento
En el bloque hermano `faed` (tramo 187..211, flanqueado por `KNOW HINT` y `NOTE B`), se identificó una matriz cuadrada exacta de $5 \\times 5$ (25 caracteres):
$$\\begin{matrix}
\\text{H} & \\text{H} & \\text{D} & \\text{H} & \\text{I} \\\\
\\text{L} & \\text{C} & \\text{T} & \\text{W} & \\text{V} \\\\
\\text{E} & \\text{I} & \\text{T} & \\text{N} & \\text{C} \\\\
\\text{I} & \\text{O} & \\text{H} & \\text{E} & \\text{H} \\\\
\\text{O} & \\text{I} & \\text{O} & \\text{R} & \\text{C}
\\end{matrix}$$
- Se evaluó si las letras de `dbbi` actúan como coordenadas fila/columna sobre esta matriz Polybius (y sobre la matriz transpuesta y la estándar de Polybius).
- Se probaron modalidades de coordenadas: todos los dígitos mod 5, solo los caracteres $\\le 5$ (`a..e`, 58 letras = 29 pares exactos), pares directos, pares transpuestos, y transposición fraccionada Bifid.

### 144.2 Ejecución y Resultados
- **Script:** [`experimento_144_polybius_faed_dbbi.py`](experimento_144_polybius_faed_dbbi.py).
- **Candidatos evaluados:** 146 secuencias generadas en texto plano, minúsculas, combinaciones con `enter`/`thispassword`, y hashes `sha256` (`shabef`).
- **Operaciones AES:** **876 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

