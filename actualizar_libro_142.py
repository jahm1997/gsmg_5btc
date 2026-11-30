nueva_seccion = """
## 107. Experimento 142: Las 13 y 12 Sumas de Palabras de dbbi y el Invariante 392 (2 x 196 Génesis)

### 142.1 Fundamento Matemático
Se analizó la partición de `dbbi` en sus 13 palabras de 7 caracteres ($13 \\times 7 = 91$):
- La palabra 4 (`gebebbg`) está compuesta exclusivamente por números primos $\\{7,5,2,5,2,2,7\\} \\implies$ Suma Total = 30, Suma Primos = 30. En binario de primos: $1111111_2 = 127$ (`ASCII 127 = DEL`).
- Suma total de los 91 caracteres de `dbbi`: **422**.
- Al sustraer la palabra 4 (`DEL` / "zeroed out"): $422 - 30 = \\mathbf{392}$.
- **Invariante Génesis:** El tablero de la Fase 0 tiene $14 \\times 14 = 196$ celdas. La suma de las 12 palabras restantes es **exactamente el doble del tablero Génesis** ($392 = 2 \\times 196$).
- Suma de primos sin la palabra 4: $234 - 30 = \\mathbf{204}$ ($2 \\times 102$).
- En módulo 26, las dos primeras sumas son $27 \\equiv 1$ y $30 \\equiv 4$, que en base-1 generan las letras `'A'` y `'D'` (coincidencia con `{1},{4},{21}` / ADU).

### 142.2 Ejecución y Resultados
- **Script:** [`experimento_142_sumas_palabras_dbbi_392_genesis.py`](experimento_142_sumas_palabras_dbbi_392_genesis.py).
- **Candidatos evaluados:** 124 variantes numéricas, alfabéticas (A=0 y A=1), invariantes 392/204, y hashes `sha256` (`shabef`).
- **Operaciones AES:** **744 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

