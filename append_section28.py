content = """

### 28. Exps 171 y 172 (Interaccion 144 Bits x 144 Coprimos y Desglose Semantico de Shabef/Anstoo)
- **Exp 171 (144 Bits sobre los 144 Coprimos de faed):**
  - Se descubrio que la mascara `bits144` (`abba1` + `abba2`) contiene **exactamente 67 ceros** y 77 unos.
  - ¡67 es la longitud exacta de `agda` (`lastwordsbeforearchichoice`)!
  - Se evaluo el subconjunto de 67 caracteres coprimos como entero decimal -> hex -> ASCII (metodo agda/cfob) produciendo `hex_z` (`3d5ac13b732cd7b2...`).
  - Se evaluaron desplazamientos modulares (char +/- bit mod 9), matrices 12x12 y 16x9.
  - Probados contra los 4 oraculos y en Receta Cosmica (56 candidatos) -> **0 hits reales**.
- **Exp 172 (Desglose de 'shabef our first hint is your last command' y 'shabef anstoo'):**
  - Se evaluaron 612 combinaciones semanticas de primeros hints (`HASHTHETEXT`, `theseedisplanted`), ultimos comandos (`theone`, `ciaobella`, `enter`), y respuestas previas (`causality`, `theflowerblossoms...`) bajo SHA-256 (`shabef`) y como frases concatenadas.
  - Evaluados contra los 4 oraculos AES -> **0 hits reales**.
"""

with open('puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'a', encoding='utf-8') as f:
    f.write(content)

print("Updated EL_GRAN_LIBRO_DE_FALLOS_GSMG.md with Section 28!")

