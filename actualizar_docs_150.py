nueva_sec44 = """
## 44. La Hipótesis del Reloj y la Directriz del Arquitecto ("One for one, four for one") (Experimento 150)

### 44.1 Planteamiento y Evidencia
Exploración de la lectura en sentido horario (CW) de las 12 celdas del triángulo superior (`ebigcgbhhbbe` / `529737288225`) y de la regla "One for one, four for one" como patrón de saltos alternados (+1, +4) en `dbbi`:
- **Script:** [`experimento_150_reloj_arquitecto_1_4_salph.py`](../experimento_150_reloj_arquitecto_1_4_salph.py).
- **Operaciones AES:** 672 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec44)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec31 = """

---

## 31. Experimento 150: La Hipótesis del Reloj y la Directriz del Arquitecto ("One for one, four for one")

- **Objetivo:** Auditar la lectura circular horaria de las 12 celdas coloreadas (`ebigcgbhhbbe`) y la directriz "1 for 1, 4 for 1" en saltos sobre `dbbi`.
- **Métricas:** 112 variantes evaluadas $\to$ **672 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** La ordenación angular horaria y los saltos 1:4 no generan directamente la clave; delimitan el espacio de permutación de la geometría del tablero.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec31)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

