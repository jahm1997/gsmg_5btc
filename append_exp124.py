exp124_text = """
---

## 124. EXPERIMENTO 124: EVALUACIÓN DE LA NOTA B, ECUACIÓN TOE Y VÍNCULO HUMANO (#66573) SOBRE LOS CANDADOS DE 80 BYTES

### 124.1 Fundamento Matemático y Conexión Textual
1. **La Directriz de FAED:**
   En `faed` (tokens 179..233), el texto continuo dicta:
   $$\\mathbf{KNOW\\;HINT} \\quad \\dots \\quad \\mathbf{NOTE\\;B} \\quad \\dots \\quad \\mathbf{FOR\\;HERE\\;EVEN\\;SOVIET}$$
   Señalando explícitamente hacia la **Nota B** de Phase 2, una pista que el creador confirmó como activa (*"Theory of everything is also still a valid path"*, *"At least higher than sqrt(-1)"*, *"42"*).
2. **La Ecuación ToE:**
   $$\\#\\;X\\;2\\;S\\;H\\;4\\;Y\\;0\\;Q\\;B\\;15\\;\\#$$
   - $S = 32$ (Klingon).
   - $H = -42$ (Respuesta al Universo $\\times -1$).
   - $Q = 82$ (Swordless fish / Puntero Azul al Yin).
   - $B = ((BV80605001911AP) - \\sqrt{-1})^2 \\to 26, -16, 16, 25$.
   - **Invariante Sagrado:** Lado izquierdo $2S + 4H = 2(32) + 4(-42) = 64 - 168 = \\mathbf{-104}$ (biyectivo con los 104 bits de `abba1`, $\\pi(570) = 104$ y `#FEFEFE`).
3. **Vínculo Humano del Creador (#66573 / #66574):**
   *\"My close friends have the best chance of solving it... NOTE: that is a hint\"*.
   Se incorporaron las entidades del círculo íntimo: Lucy (*\"Better Half\"*, `17ucy...`), Jeroen Bogers, Rotterdam, Salvation, y el origen en el *\"rickroll effect\"* (`Never gonna give you up`).

### 124.2 Ejecución y Resultados
- Script: [`experimento_124_nota_b_toe_salph.py`](experimento_124_nota_b_toe_salph.py).
- Contraseñas base evaluadas: 511 combinaciones.
- Pruebas de descifrado AES ejecutadas sobre `salph_inner` y `p32_trailing`: **8,176 operaciones** (4 modos $\\times$ 2 KDFs).
- **Resultado:** **0 hits legibles.**
- **Conclusión Técnica:**
  Las expresiones alfanuméricas directas de la Nota B ($B=26, -16$, etc.) y sus concatenaciones con las entidades personales no abren directamente los candados de 80 bytes. La ecuación ToE opera como un respaldo teórico del sistema dimensional ($104$, $82$, $42$), no como una contraseña literal en texto plano.
"""

for p in ["puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md", "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"]:
    with open(p, "a", encoding="utf-8") as f:
        f.write(exp124_text)
    print("Appended Exp 124 to", p)

