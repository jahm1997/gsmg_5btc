nueva_seccion = """
## 115. Experimento 150: La Hipótesis del Reloj y la Directriz del Arquitecto ("One for one, four for one")

### 150.1 Fundamento
Se evaluaron dos hipótesis inspiradas en las sincronías de las 12 celdas coloreadas y las palabras del Arquitecto:
1. **La Hipótesis del Reloj (Lectura Horaria de las 12 Celdas):**  
   Al calcular el ángulo de las 12 celdas del triángulo superior respecto al centro geométrico $(6.5, 6.5)$ del tablero $14 \\times 14$, se ordenaron en sentido horario (CW):  
   $$\\text{Cadena Horaria: } \\texttt{ebigcgbhhbbe} \\implies \\text{Dígitos: } 529737288225$$  
   Y en sentido antihorario (CCW): $\\texttt{ebbhhbgcgibe}$.
2. **Directriz "One for one, four for one" (1 for 1, 4 for 1):**  
   - Interpretación de coordenadas: $(1, 1)$ y $(4, 1) / (1, 4)$. En la coordenada $(1, 4)$ del triángulo superior de `dbbi` reside la letra `'h'`.
   - Interpretación de saltos en `dbbi`: saltos alternados de $[+1, +4, +1, +4...]$ produciendo 37 letras (`dbfbbehaeiggbeehhhbfefbbcgeecbibfgeee`), saltos $[+4, +1...]$, y saltos de $+5$ letras ($1+4=5$, 19 letras).
   - Frases canónicas literales del Arquitecto y combinaciones con `enter`, `thispassword` y `shabef`.

### 150.2 Ejecución y Resultados
- **Script:** [`experimento_150_reloj_arquitecto_1_4_salph.py`](experimento_150_reloj_arquitecto_1_4_salph.py).
- **Candidatos evaluados:** 112 variantes de alta precisión.
- **Operaciones AES:** **672 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

