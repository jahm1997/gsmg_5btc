nueva_sec43 = """
## 43. Extracción de las 12 Celdas Coloreadas del Triángulo Superior de dbbi (Experimento 149)

### 43.1 Planteamiento y Evidencia
Extracción de las 12 celdas coloreadas en el triángulo superior estricto $r < c$ de la grilla $14 \\times 14$ poblada por `dbbi`:
- Coordenadas: $(0,5), (0,13), (1,2), (1,4), (1,10), (2,7), (3,4), (3,6), (4,8), (5,6), (5,10), (6,11)$.
- Letras: `bgbhiehebbcg` (dígitos `[2, 7, 2, 8, 9, 5, 8, 5, 2, 2, 3, 7]`, suma exactísima = 60).
- Máscara de primalidad: `111001011111` (9 de 12 son primos).
- **Script:** [`experimento_149_extraccion_12_celdas_triangulo.py`](../experimento_149_extraccion_12_celdas_triangulo.py).
- **Operaciones AES:** 558 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec43)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec30 = """

---

## 30. Experimento 149: Extracción de las 12 Celdas Coloreadas del Triángulo Superior de dbbi

- **Objetivo:** Extraer las 12 celdas coloreadas de Génesis que caen estrictamente en el triángulo superior de `dbbi` ($T_{13} = 91$).
- **Métricas:** Letras `bgbhiehebbcg` (suma 60, 9 primos) $\to$ 93 variantes $\times$ 6 KDFs $\to$ **558 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** El subconjunto de 12 celdas es una propiedad geométrica estricta de la proyección triangular, pero requiere el ensamblaje completo con la directriz del autor.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec30)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

