nueva_seccion = """
## 100. Experimento 135: La Cruz de 127 (DEL) en la Matriz 13x7 y 7x13 de dbbi

### 135.1 Fundamento
Bajo la regla canónica de primos confirmada por el creador ({b,c,e,g} -> 1, {a,d,f,h,i} -> 0):
- En la matriz $13 \\times 7$, la Fila 4 (`gebebbg`) produce $1111111_2 = 127$ (`ASCII 127 = DEL`), explicando literalmente 'some characters need to be zeroed out'.
- En la matriz $7 \\times 13$, la Columna 6 (`bbbbcbb`) produce $1111111_2 = 127$ (`ASCII 127 = DEL`).
- Fila 4 y Columna 6 forman una cruz ortogonal perfecta de 127 (`DEL`).
- Fila 0 en LSB vale exactamente 86 (equilibrio Yin-Yang) y Fila 6 vale 10 (`LF` / `\\n` / 'enter').

### 135.2 Ejecución y Resultados
- **Script:** [`experimento_135_cruz_127_dbbi.py`](experimento_135_cruz_127_dbbi.py).
- **Candidatos evaluados:** 96 combinaciones de secuencias de bytes crudas, con DEL removido, con DEL puesto a cero, y sus hashes `sha256`.
- **Operaciones AES:** 576 pruebas de descifrado sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.


## 101. Experimento 136: Convergencia de los 11 Tokens VIC de dbbi y las 11 Letras de 'WITHOUTFURTHERADO'

### 136.1 Fundamento
Al parsear `dbbi` como un cifrado VIC con dígitos de escape (1, 4) (identificados por ser las letras menos frecuentes `a`=1 y `d`=4, y por la pista de Telegram #6913 `{1},{4},{21}`):
- Los 91 caracteres se comprimen en exactamente **84 tokens** ($12 \\times 7$).
- Esos 84 tokens están compuestos por exactamente **11 símbolos únicos**.
- La frase del Poema 2020 (*"without further ado"*) contiene **exactamente 11 letras únicas** (`A, D, E, F, H, I, O, R, T, U, W`).
- La diagonal $8k+7$ del conejo en Génesis contiene **exactamente 11 números primos**.

### 136.2 Ejecución y Resultados
- **Script:** [`experimento_136_withoutfurtherado_dbbi_salph.py`](experimento_136_withoutfurtherado_dbbi_salph.py).
- **Candidatos evaluados:** 32 variantes alfabéticas y numéricas (por frecuencia en inglés, frecuencia en frase, orden alfabético, primos diagonales y dígitos hexadecimales).
- **Operaciones AES:** 192 pruebas de descifrado.
- **Resultado:** 0 hits legibles.


## 102. Experimento 137: Interacción Vigenère/Beaufort entre los 13 Bytes de dbbi y 'matrixsumlist' (13 letras)

### 137.1 Fundamento
En el layout físico de SalPhaseIon, el bloque `dbbi` (13 grupos de 7 bits) se encuentra adyacente al bloque binario de 104 bits que deletrea `matrixsumlist` (exactamente 13 letras ASCII). Se evaluaron operaciones de adición modular, sustracción (Vigenère), inversión (Beaufort) y XOR entre los 13 bytes de `dbbi` y las 13 letras de `matrixsumlist`.

### 137.2 Ejecución y Resultados
- **Script:** [`experimento_137_dbbi_matrixsumlist_vigenere.py`](experimento_137_dbbi_matrixsumlist_vigenere.py).
- **Candidatos evaluados:** 60 candidatos derivados de XOR, suma, resta y Beaufort con `matrixsumlist`.
- **Operaciones AES:** 360 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

