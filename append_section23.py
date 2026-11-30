sec23_text = """
---

## 23. Evaluación de la Involución H8 sobre Frases Terminales y Bloques de Endgame (Experimento 125)

### 23.1 Alcance de la Involución H8
Tras la demostración de la Fórmula 19 (donde la transformación de involución H8 decodificó los 24 bits de color de Génesis en `'C'`, `DEL (127)` y `'o'`), se evaluó su extensión sistemática sobre las entidades semánticas del endgame:
- Frases del Arquitecto: `ciao bella o`, `ciaobellao`, `theone`.
- Respuestas de Fase 3.2: `HALF AND BETTER HALF`, `Lucy`.
- Directrices de `faed`: `POINT TO YIN`, `NOTE B`, `KNOW HINT`, `FOR HERE EVEN SOVIET`.
- Etiquetas de SalPhaseIon: `thispassword`, `matrixsumlist`, `enter`, `salvation`, `yinyang`, `bbaebhhffcci`.

### 23.2 Resultados Criptográficos
A través de `experimento_125_involucion_h8_frases_terminales.py`, se evaluaron **2,784 operaciones de descifrado AES** (348 formas H8 bajo H8 directo, bit-reversal simple, hex string, SHA-256 hex/raw y doble SHA-256) sobre los 4 oráculos (`salph_inner`, `p32_trailing`, `urlblob`, `cosmic`).
- **Resultado:** 0 hits legibles.
- **Conclusión Técnica:** La regla H8 es un operador a nivel de bitstream de celdas gráficas/espaciales del tablero, no un cifrador de texto plano sobre cadenas alfanuméricas completas.
"""

with open("puzzles/gsmg_5btc/formulas/solution_race.md", "a", encoding="utf-8") as f:
    f.write(sec23_text)
print("Section 23 appended to solution_race.md")
