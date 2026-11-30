content = """

### 21. Exps 157 a 159 (La Ilusion de Jastrow Pato/Conejo, Lucy y la Dualidad de salph_inner)
- **Exp 157 (Hipotesis del Pato-Conejo de Jastrow y Lucy):**
  - Se evaluo formalmente la Ilusion del Pato-Conejo de Joseph Jastrow (1892) y Ludwig Wittgenstein (*Philosophical Investigations*), cruzada con Lewis Carroll, el reverendo Robinson Duckworth (el pato de Alicia), el cifrado de flujo Rabbit (RFC 4503), el criptosistema LUC, y las combinaciones foneticas 'Lucky Duck' / 'Lucho Duck' / 'Lucy and Duck' junto a las dos direcciones on-chain (`1GSMG1...` y `17ucy1...`).
  - Evaluados 325 candidatos con MD5 y SHA256 contra los 4 oraculos AES -> **0 hits**.
- **Exp 158 (Las Dos Piezas de salph_inner y el Esquema de Doble Clave):**
  - Desglose estructural de `salph_inner` partido por `enter`: Linea 1 (32 bytes CT, salt `3ab585348552415d`) y Linea 2 (48 bytes CT).
  - Pruebas de descifrado independiente con IV=salt, IV=0, y encadenado, asi como claves cruzadas `(ourfirsthintisyourlastcommand) x (anstoo)`.
  - **Falso Positivo Detectado y Descartado:** Una combinacion (`1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBeciao bella`) produjo un byte inicial `'1'` y padding `0x01` valido. La inspeccion cientifica revelo un ratio imprimible de solo el 40.5% (ruido binario) y 0 claves privadas validas -> **Descartado con certeza**.
- **Exp 159 (head_21, tail_64 y la Dualidad en Espejo):**
  - Se tomo `tail_64` (64 letras tras `YOUWON`) y se dividio en dos mitades simetricas de 32 letras: `half1` (32) y `half2` (32), representando a Half (GSMG) y Better Half (Lucy).
  - Se evaluaron lecturas inversas en espejo (perspectiva pato vs conejo), y descifrados polialfabeticos Vigenere y Beaufort con claves de dualidad (`DUCK`, `RABBIT`, `JASTROW`, `LUCY`, `GSMG`) -> 122 candidatos -> **0 hits**.

### 22. Exps 160 a 162 (El Libro 'Cosmic Duality' Time-Life 1991, Bases Numericas y Lecturas del Pato en el Tablero 14x14)
- **Exp 160 y 160b (El Libro Fisico 'Cosmic Duality' de 1991):**
  - En la pista oficial de 2022, el autor fotografio el libro real *Cosmic Duality* (Time-Life Books, serie *Mysteries of the Unknown*, 1991), cuya portada muestra un Yin-Yang cosmico de dos galaxias girando en sentidos opuestos.
  - Se probaron todos sus metadatos: titulos, ISBNs (`080947535X`, `9780809475353`, `0809475368`, `9780809475360`), catalogo de la Biblioteca del Congreso (`BL65.C8 C67 1991`), y nombres de capitulos (*'The Primal Division'*, *'The Constant Struggle'*, *'Forces in the Balance'*, *'Dance of the Opposites'*).
  - Probados como claves directas y como el ingrediente `yinyang` en 1,134 variantes de la Receta Cosmica H8 -> Se identifico 1 falso positivo en `p32` con primer byte `'K'` (ratio 34.1%, byte no ASCII en pos 2, 0 WIFs) -> **0 hits reales**.
- **Exp 161 (Bases Numericas en dbbi y faed):**
  - Se verifico si `dbbi` (91) o `faed` (570) podian interpretarse como un gran numero decimal donde una letra representara el cero (como `agda` y `cfob`), o en base 9 pura / biyectiva.
  - Todos los mapeos arrojaron secuencias con ratios imprimibles < 0.40. Confirmado que `dbbi` y `faed` no son representaciones directas de numeros enteros decimales.
- **Exp 162 (La Perspectiva del Pato en la Cuadricula Genesis 14x14):**
  - Se aplicaron transformaciones de perspectiva a la matriz Genesis 14x14: sentido horario (CW), centrifuga (desde el centro hacia afuera), Boustrophedon por filas/columnas, e inversion binaria (0 <-> 1).
  - La lectura CCW hacia afuera produjo el inicio `'jb'` (iniciales del creador Jrk Bgrt), y la lectura CW produjo `'45wu0wt5541v1s5'`. Todas evaluadas contra los 4 oraculos -> **0 hits**.
"""

with open('puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'a', encoding='utf-8') as f:
    f.write(content)

print("Updated EL_GRAN_LIBRO_DE_FALLOS_GSMG.md successfully!")

