exp125_text = """
---

## 125. EXPERIMENTO 125: APLICACIÓN DE LA INVOLUCIÓN H8 SOBRE FRASES TERMINALES, DIRECTRICES FAED Y TOKENS ENDGAME

### 125.1 Hipótesis y Fundamento Criptográfico
1. **La Regla H8 (Fórmula 19):**
   Demostrado de forma inapelable que la transformación de involución H8 (*reverse bits per byte, reverse byte order*) decodifica los 24 bits de color de Génesis (`0xf6fec2`) en `0x43 7f 6f` $\\to$ `'C'`, `DEL (127)` y `'o'`.
2. **Extensión a Frases Terminales y Bloques de Endgame:**
   Se aplicó la transformación H8 a las frases finales del Arquitecto (`ciao bella o`, `ciaobellao`, `theone`, `I REALLY HOPE YOURE THE ONE CIAO BELLA O`), a la frase VIC de Phase 3.2 (`HALF AND BETTER HALF`, `BETTER HALF`, `Lucy`), a las directrices de `faed` (`POINT TO YIN`, `KNOW HINT`, `NOTE B`, `FOR HERE EVEN SOVIET`, `FOUR THEM`), y a las etiquetas estructurales de SalPhaseIon (`thispassword`, `matrixsumlist`, `enter`, `salvation`, `yinyang`, `bbaebhhffcci`).
3. **Modos de Evaluación:**
   - Bytes directos de H8
   - Bit-reversal simple sin inversión de orden
   - Representación hexadecimal de H8
   - SHA-256 de H8 (hexadecimal y digest binario)
   - Doble SHA-256 de H8
   Evaluados contra los 4 oráculos (`salph_inner`, `p32_trailing`, `urlblob`, `cosmic`) bajo KDFs OpenSSL `sha256` y `md5`.

### 125.2 Resultados de Ejecución
- Script: [`experimento_125_involucion_h8_frases_terminales.py`](experimento_125_involucion_h8_frases_terminales.py).
- Candidatos H8 generados: 348 formas.
- Pruebas AES ejecutadas: **2,784 operaciones**.
- **Resultado:** **0 hits legibles (ratio $\\ge 0.65$).**
- **Conclusión Técnica:**
  La involución H8 opera de manera demostrada sobre flujos binarios de celdas y colores a nivel de bits crudos (como en los 24 colores de la espiral Génesis), pero no desbloquea directamente los oráculos cuando se aplica a cadenas ASCII completas de prosa.
"""

for p in ["puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md", "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"]:
    with open(p, "a", encoding="utf-8") as f:
        f.write(exp125_text)
    print("Appended Exp 125 to", p)

