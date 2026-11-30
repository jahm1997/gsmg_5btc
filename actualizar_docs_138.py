nueva_sec32 = """
## 32. Teoría de Coprimalidad de Euler (phi(91) = 72) y Partición Local de dbbi (Experimento 138)

### 32.1 Planteamiento y Fundamento Aritmético
Se evaluó el impacto de la teoría de números sobre los 91 símbolos de `dbbi`:
- **Función Totiente de Euler:** $\\phi(91) = \\phi(7 \\times 13) = 6 \\times 12 = 72$.
  Las 72 posiciones coprimas generan 72 bits de primalidad $\\to$ exactamente 9 bytes.
  Las 19 posiciones no coprimas corresponden a los múltiplos de 7 y 13. En los múltiplos de 7 (los 13 cierres de palabra): `bbeeghhbbebge` (11 primos y 2 compuestos).
- **Coprimalidad Local:** $\\gcd(d, i) = 1$ particiona las 91 posiciones en 55 celdas coprimas (número de Fibonacci $F_{10}$) y 36 celdas no coprimas ($6^2$).
- **Script:** [`experimento_138_coprimos_euler_phi91_dbbi.py`](../experimento_138_coprimos_euler_phi91_dbbi.py).
- **Operaciones AES:** 276 pruebas sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec32)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec19 = """

---

## 19. Experimento 138: Teoría de Coprimalidad de Euler (phi(91) = 72) y Partición Local de dbbi

- **Objetivo:** Explorar la estructura de números primos, compuestos y coprimos sobre los 91 símbolos de `dbbi`.
- **Métricas:** 46 secuencias derivadas de la función totiente $\\phi(91) = 72$, los 13 múltiplos de 7 (`bbeeghhbbebge`), y la partición local $\\gcd(d, i) = 1$ (55 celdas Fibonacci vs 36 cuadráticas) $\\to$ **276 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** La propiedad de coprimalidad refleja el armazón matemático del autor, pero no entrega directamente la clave AES sin el paso de sustitución o combinación correspondiente.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec19)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

