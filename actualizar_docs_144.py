nueva_sec38 = """
## 38. Decodificación Polybius y Bifid de dbbi mediante la Matriz 5x5 de faed (Experimento 144)

### 38.1 Planteamiento y Evidencia
La matriz $5 \\times 5$ (25 caracteres `HHDHI LCTWV EITNC IOHEH OIORC`) ubicada en `faed` (tramo 187..211 entre `KNOW HINT` y `NOTE B`):
- Prueba sistemática de `dbbi` como coordenadas Polybius (mod 5, caracteres `a..e` $\\le 5$, y Bifid).
- **Script:** [`experimento_144_polybius_faed_dbbi.py`](../experimento_144_polybius_faed_dbbi.py).
- **Operaciones AES:** 876 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec38)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec25 = """

---

## 25. Experimento 144: Decodificación Polybius y Bifid de dbbi mediante la Matriz 5x5 de faed

- **Objetivo:** Auditar si la matriz cuadrada $5 \\times 5$ de `faed` (tramo 187..211) actúa como tablero de Polybius para decodificar las letras `a..e` (1..5) de `dbbi`.
- **Métricas:** 146 variantes generadas (pares directos, inversos, Bifid y `shabef`) $\to$ **876 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** La matriz de 25 caracteres de `faed` no es un tablero de coordenadas simple para `dbbi`; forma parte del mensaje interno de `faed`.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec25)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

