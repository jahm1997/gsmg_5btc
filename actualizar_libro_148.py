nueva_seccion = """
## 113. Experimento 148: El Tablero Triangular 14x14 de dbbi (T_13 = 91) y el Asalto Geométrico de Ajedrez Budista

### 148.1 Fundamento Matemático
Se demostró formalmente la causa geométrica de la longitud de `dbbi`:
- El tablero de la Fase 0 (Génesis) es de $14 \\times 14 = 196$ celdas.
- La diagonal principal tiene 14 celdas.
- El **triángulo superior estricto ($r < c$)** contiene exactamente:
  $$\\frac{14 \\times 13}{2} = \\mathbf{91 \\text{ celdas}} = T_{13} = \\text{len}(dbbi)$$
- El triángulo inferior estricto ($r > c$) contiene exactamente 91 celdas.
- En la Fase 3.2, la directriz de ajedrez budista especificó: *"A square board as wide as the first one seen"* (ancho 14).
- Se proyectó `dbbi` sobre el triángulo superior de $14 \\times 14$, evaluando sumas de filas, columnas, matriz simétrica, y la posición del Rey en c6 (índice 27, letra `'e'`, con entorno `'habgghhe'`).

### 148.2 Ejecución y Resultados
- **Script:** [`experimento_148_triangulo_14x14_dbbi_chess.py`](experimento_148_triangulo_14x14_dbbi_chess.py).
- **Candidatos evaluados:** 100 secuencias de sumas de tablero, frases de ajedrez y hashes `sha256` (`shabef`).
- **Operaciones AES:** **600 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

