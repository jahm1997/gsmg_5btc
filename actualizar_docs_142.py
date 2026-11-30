nueva_sec36 = """
## 36. Las 13 y 12 Sumas de Palabras de dbbi y el Invariante 392 (2 x 196 Génesis) (Experimento 142)

### 36.1 Planteamiento y Evidencia
Análisis de la partición de las 13 palabras de 7 caracteres de `dbbi`:
- Palabra 4 (`gebebbg`) suma 30 (todos primos $\\implies$ DEL / 127).
- Suma total de las 12 palabras restantes: **392 = 2 x 196** (el doble del tablero Génesis $14 \\times 14$).
- Primeras sumas en mod 26: $27 \\equiv 1$ y $30 \\equiv 4$ (`A`, `D` de ADU).
- **Script:** [`experimento_142_sumas_palabras_dbbi_392_genesis.py`](../experimento_142_sumas_palabras_dbbi_392_genesis.py).
- **Operaciones AES:** 744 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec36)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec23 = """

---

## 23. Experimento 142: Las 13 y 12 Sumas de Palabras de dbbi y el Invariante 392 (2 x 196 Génesis)

- **Objetivo:** Auditar si las sumas de las 12 palabras sin la fila 4 (`DEL`) y el invariante 392 ($2 \\times 196$ celdas de Génesis) abren los oráculos finales.
- **Métricas:** 124 candidatos numéricos, alfabéticos (`ADFQRC...`) y combinados con `shabef` $\\to$ **744 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** El invariante 392 confirma la ligadura estructural entre `dbbi` y el tablero Génesis, pero actúa como medida de control de integridad de la matriz.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec23)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

