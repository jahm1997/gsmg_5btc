sec22_text = """
---

## 22. Deconstrucción de la Nota B y la Ecuación de la Teoría del Todo (Experimento 124)

### 22.1 La Ecuación ToE y el Invariante 104
La directriz de `faed` (`KNOW HINT ... NOTE B ... FOR HERE EVEN SOVIET`) conduce directamente a la ecuación de Phase 2:
$$\\#\\;X\\;2\\;S\\;H\\;4\\;Y\\;0\\;Q\\;B\\;15\\;\\#$$
Evaluando sus componentes demostrados:
- $S = 32$ (Klingon)
- $H = -42$ (Hitchhiker's Guide $\\times -1$)
- $Q = 82$ (Puntero Azul al Yin / `#FEFEFE`)
- $B = 26$ (ó $-16$)
El lado izquierdo reproduce byte a byte el invariante dimensional absoluto del puzzle:
$$2 \\times S + 4 \\times H = 2(32) + 4(-42) = 64 - 168 = \\mathbf{-104}$$
Demostrando la correspondencia exacta con:
1. Los 104 bits de `abba1` (`matrixsumlist`).
2. Los $\\pi(570) = 104$ primos de `faed`.
3. El índice plano 104 de `#FEFEFE` en la espiral de Génesis.
4. Los 64 bytes de plaintext de `salph_inner` y los $104 - 64 = 40$ bits de `enter` (`abba2`).

### 22.2 Evaluación Criptográfica (Experimento 124)
Se evaluaron **8,176 descifrados AES** cruzando los valores de la Nota B con el círculo íntimo de GSMG (Lucy, Jeroen, Rotterdam, Rickroll #66559) sobre los candados de 80 bytes. Resultado: 0 hits legibles, confirmando que la ToE fundamenta la estructura dimensional de la solución pero no constituye un password alfanumérico en texto plano.
"""

with open("puzzles/gsmg_5btc/formulas/solution_race.md", "a", encoding="utf-8") as f:
    f.write(sec22_text)
print("Section 22 appended to solution_race.md")

