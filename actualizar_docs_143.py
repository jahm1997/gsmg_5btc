nueva_sec37 = """
## 37. Biyicción de las 13 Palabras de dbbi con las 13 Celdas Compuestas del Conejo (Experimento 143)

### 37.1 Planteamiento y Evidencia
Las 24 celdas del conejo en Génesis ($8k+7$) se dividen en 11 celdas primas y **13 celdas compuestas**:
- $\\{15, 39, 55, 63, 87, 95, 111, 119, 135, 143, 159, 175, 183\\}$.
- Mapeo biyectivo 1 a 1 contra las **13 palabras de `dbbi`**: diferencias, sumas, XOR y reducciones modulares (mod 26 y mod 128).
- **Script:** [`experimento_143_conejo_compuestas_dbbi.py`](../experimento_143_conejo_compuestas_dbbi.py).
- **Operaciones AES:** 1,674 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec37)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec24 = """

---

## 24. Experimento 143: Biyicción de las 13 Palabras de dbbi con las 13 Celdas Compuestas del Conejo

- **Objetivo:** Probar la correspondencia 1:1 entre las 13 palabras de `dbbi` y las 13 celdas compuestas de la diagonal $8k+7$ del conejo.
- **Métricas:** 279 variantes algebraicas y modulares $\to$ **1,674 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** La partición 11 primas / 13 compuestas ratifica la simetría del diseño, pero la clave requiere el siguiente nivel de integración.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec24)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

