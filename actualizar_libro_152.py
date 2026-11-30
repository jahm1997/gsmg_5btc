nueva_seccion = """
## 117. Experimento 152: El Bloque de 6 Letras de #FEFEFE en faed y el Ancla 64 de salph_inner

### 152.1 Fundamento
El bloque `faed` contiene exactamente 570 caracteres ($95 \\times 6$), asignando exactamente 6 letras a cada una de las 95 celdas '0' (claras) del tablero Génesis de $14 \\times 14$:
- La celda singular `#FEFEFE` (fila 7, columna 4) recibe bloques de 6 letras específicos según la lectura:
  1. **Lectura por Columnas (Col-major, celda #64 del tablero):** bloque #24 $\\to$ `egdebh` (dígitos `574528`).
  2. **Lectura por Filas (Row-major, celda #104 del tablero):** bloque #52 $\\to$ `iicecb` (dígitos `993532`).
  3. **Espiral Fase 0:** bloque #77 $\\to$ `eieeec` (`595553`).
  4. **Espiral Ulam:** bloque #12 $\\to$ `eifgbf` (`596726`).
- Se evaluaron estas secuencias en texto plano, números, máscaras de primos, cruces con las anclas 64, 104, `#FEFEFE`, `101010`, y las etiquetas `enter`, `thispassword` bajo el operador `shabef`.

### 152.2 Ejecución y Resultados
- **Script:** [`experimento_152_fefefe_bloque6_faed.py`](experimento_152_fefefe_bloque6_faed.py).
- **Candidatos evaluados:** 204 variantes de alta especificidad geométrica.
- **Operaciones AES:** **1,224 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

