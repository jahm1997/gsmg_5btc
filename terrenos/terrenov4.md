# Terreno v4 · Auditoría de `tokenize_ab`, Equilibrio $210 = 7\#$ y Cronología de Candados

**Fecha:** 2026-11-13  
**Objetivo:** Verificar y documentar las propiedades exactas de `tokenize_ab(dbbi)` (69 tokens) y `tokenize_ab(faed)` (483 tokens), la partición $24 \times 23 = 552$ (media $210 = 2 \times 3 \times 5 \times 7$), los 62 tokens con prefijo `'b'` y 47 con prefijo `'a'`, el Digram IC ($I_2$), y el cruce con los tres oráculos AES (`ct_p32_trailing`, `salph_inner`, `ct_cosmic`).

---

## 1. Verificación de la Frontera 27 en `dbbi` (`youwon`)

En `dbbi` (91 caracteres), los primeros 27 caracteres corresponden al segmento de `vic` / `youwon` en $s_0 = (\text{dbbi} - \text{M91}) \pmod{26}$. Al aplicar `tokenize_ab`:

- **`dbbi[0:27]`** (`dbbibfbhccbegbihabebeihbegg`): produce exactamente **19 tokens limpios** sin partir ningún token doble en el índice 27:
  `['d', 'bb', 'i', 'bf', 'bh', 'c', 'c', 'be', 'g', 'bi', 'h', 'ab', 'e', 'be', 'i', 'h', 'be', 'g', 'g']`
- **`dbbi[27:]`** (`tail_64`, 64 caracteres): produce exactamente **50 tokens limpios**.
- **Total:** $19 + 50 = \mathbf{69\text{ tokens}}$.

---

## 2. Los 62 Tokens con Prefijo `'b'` y 47 Tokens con Prefijo `'a'`

Al extraer todos los tokens dobles generados por `tokenize_ab`:

| Prefijo | En `dbbi` | En `faed` | Total (`dbbi` + `faed`) |
| :--- | :---: | :---: | :---: |
| **`a*`** | 2 | 45 | **47** (igual a los 47 simples de `dbbi`) |
| **`b*`** | 20 | 42 | **62** (longitud exacta de la clave de Fase 3.2) |
| **Total dobles** | **22** | **87** | **109** (primo) |

### Segundas letras extraídas:
- **62 segundas letras de `b*` (`dbbi + faed`):**
  `bfheieeebhafebfeeffedgafbaehdihcggeggchiiahagfbbcceiffeeciibda`
- **42 segundas letras de `b*` (solo `faed`):**
  `dgafbaehdihcggeggchiiahagfbbcceiffeeciibda`
- **47 segundas letras de `a*` (`dbbi + faed`):**
  `bbebdafeihibgecgfahedgaieiegiehhgfgdhcehfbaghih`
- **45 segundas letras de `a*` (solo `faed`):**
  `ebdafeihibgecgfahedgaieiegiehhgfgdhcehfbaghih`

### Cruce de los 62 caracteres de `b*` con la contraseña de Fase 3.2 (`pw32`, 62 chars):
`pw32 = jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple`
- `pw32 + b_2nd (0..8) mod 26`: `kfjucijvfzctkjaimyoyvzosfsijrvkjkowktdlzosbnijsuckrbduvmpkqqoe`
- `pw32 - b_2nd (0..8) mod 26`: `ivvmmabndlcjchqaeoeqpnoidsavlfwfycoyhzxjysnnwzqsygjltkneluaoie`
- `pw32 + b_2nd (1..9) mod 26`: `lgkvdjkwgadulkbjnzpzwaptgtjkswlklpxluemaptcojktvdlscevwnqlrrpf`
- `pw32 - b_2nd (1..9) mod 26`: `huullzamckbibgpzdndpomnhcrzukevexbnxgywixrmmvyprxfiksjmdktznhd`

*(Ninguna produce texto plano en inglés bajo desplazamiento modular directo).*

---

## 3. Índice de Coincidencia de Monogramas ($I_1$) y Digramas ($I_2$) en `tokenize_ab`

Medido sobre los **483 tokens** de `faed` y los **552 tokens** combinados (`dbbi + faed`):

| Disposición | $I_1$ (Monogramas) | $I_2$ (Digramas) |
| :--- | :---: | :---: |
| `faed` (483) directo | `0.10446` | `0.01162` |
| `faed` (483) reversa | `0.10446` | `0.01162` |
| `faed` (483) transpuesto $69 \times 7$ por cols | `0.10446` | `0.01117` |
| `faed` (483) transpuesto $7 \times 69$ por cols | `0.10446` | `0.01008` |
| `dbbi + faed` (552) directo | `0.10034` | `0.01065` |
| `dbbi + faed` (552) $24 \times 23$ por cols | `0.10034` | `0.01060` |
| `dbbi + faed` (552) $23 \times 24$ por cols | `0.10034` | `0.00973` |

*(Nota: $I_1^2 \approx 0.10446^2 = 0.01091$, por lo que $I_2 \approx I_1^2$ en todas estas lecturas).*

---

## 4. El Equilibrio Alrededor del Primorial $210 = 2 \times 3 \times 5 \times 7$ ($24 \times 23$)

La suma total de los 552 tokens es $5.040 = 7!$. Dividida entre los 24 bloques de 23 tokens:
$$\frac{5.040}{24} = \mathbf{210.000000 \text{ exactos}}$$

- **Sumas de los 24 bloques de 23 tokens:**
  `[304, 237, 259, 167, 199, 217, 212, 186, 195, 222, 203, 160, 211, 206, 202, 198, 182, 175, 180, 191, 164, 256, 215, 299]`
- **Desviaciones respecto a 210 ($S_k - 210$):**
  `[94, 27, 49, -43, -11, 7, 2, -24, -15, 12, -7, -50, 1, -4, -8, -12, -28, -35, -30, -19, -46, 46, 5, 89]`
  - **Suma de desviaciones:** `0`
  - **Bloques $> 210$:** 10 bloques | **Bloques $< 210$:** 14 bloques

### Partición por las 24 Celdas de Color del Tablero Génesis (Amarillo vs. Azul):
- **9 posiciones Amarillas** (1-based: 5, 9, 10, 15, 18, 19, 21, 22, 24):
  `[199, 195, 222, 202, 175, 180, 164, 256, 299]`
  - **Suma total Amarillas:** **1.892** (media $\approx 210.22$)
  - **Suma primeras 7 Amarillas:** **1.337** (`LEET`)
- **15 posiciones Azules:**
  `[304, 237, 259, 167, 217, 212, 186, 203, 160, 211, 206, 198, 182, 191, 215]`
  - **Suma total Azules:** **3.148** (media $\approx 209.87$)

---

## 5. Verificación en los 3 Oráculos (`ct_p32_trailing`, `salph_inner`, `ct_cosmic`)

Se probaron en los 3 candados AES-256-CBC (con KDF `MD5` y `SHA256`, en forma directa y `hex(sha256)`):
- Las sumas `1892`, `3148`, `18923148`, `31481892`, `1337`, `5040`, `210`
- Las cadenas completas de las 24 sumas y las 23 sumas
- La cadena ASCII de 69 bytes del Modo B (`M\3A[>REJTdHOShOn[.-?1Re38Mh<[L%bw1:W>K=2E0G9>AGgBm;FA>X,NPmC7AK`59:L`)
- Las cadenas `b_62`, `a_47`, `b_62 + a_47`, `a_47 + b_62`

**Total de intentos:** 336 pruebas directas.  
**Resultado:** `0 Hits` (con validación estricta de padding PKCS#7 y legibilidad).

---

## 6. Propiedades Numéricas de los 24 Bloques y las 23 Columnas ($24 \times 23$ y $23 \times 24$)

### Simetrías y Primos en los 24 Bloques de 23 Tokens:
- **Primeras 7 filas Amarillas:** $199 + 195 + 222 + 202 + 175 + 180 + 164 = \mathbf{1.337}$ (`LEET`).
- **8.ª fila Amarilla (pos 22):** **256** ($= 2^8$).
- **9.ª fila Amarilla (pos 24):** **299** ($= 13 \times 23$).
- **Últimas 2 Amarillas:** $256 + 299 = \mathbf{555}$.
- **Total 9 Amarillas:** $1.337 + 555 = \mathbf{1.892}$ (todas caen dentro de `faed`).
- **Total 15 Azules:** **3.148** (3 primeras filas en `dbbi` = 800, 12 filas en `faed` = 2.348).
- **Diferencia (Azules $-$ Amarillas):** $3.148 - 1.892 = \mathbf{1.256}$.
- **Los 4 bloques que son números primos:**
  - Amarillo: `199` (pos 5).
  - Azules: `167` (pos 4), `211` (pos 13), `191` (pos 20) $\implies 167 + 211 + 191 = \mathbf{569}$.
  - Suma total de primos: $199 + 569 = \mathbf{768} = 3 \times 256$.

### Las 23 Columnas de la Matriz $24 \times 23$ (por capas de color):
1. **9 filas Amarillas por columna (media 82.26):**  
   `[94, 60, 81, 59, 133, 78, 79, 76, 46, 94, 84, 89, 97, 77, 105, 88, 93, 100, 74, 61, 71, 54, 99]`  
   ASCII: `^<Q;[133]NOL.^TYaMiX]dJ=G6c`
2. **12 filas Azules de `faed` por columna (media 102.08):**  
   `[116, 99, 90, 110, 128, 88, 128, 98, 89, 122, 142, 85, 81, 126, 107, 100, 106, 98, 83, 69, 105, 90, 88]`  
   ASCII: `tcZn[128]X[128]bYz[142]UQ~kdjbSEiZX`
3. **15 filas Azules totales por columna:**  
   `[149, 154, 129, 149, 171, 103, 164, 134, 127, 176, 179, 110, 120, 202, 128, 121, 143, 116, 137, 85, 120, 110, 121]`
4. **3 filas de `dbbi` por columna:**  
   `[33, 55, 39, 39, 43, 15, 36, 36, 38, 54, 37, 25, 39, 76, 21, 21, 37, 18, 54, 16, 15, 20, 33]`
5. **24 filas totales por columna:**  
   `[243, 214, 210, 208, 304, 181, 243, 210, 173, 270, 263, 199, 217, 279, 233, 209, 236, 216, 211, 146, 191, 164, 220]`
6. **Diferencia (15 Azules $-$ 9 Amarillas, media 54.6):**  
   `[55, 94, 48, 90, 38, 25, 85, 58, 81, 82, 95, 21, 23, 125, 23, 33, 50, 16, 63, 24, 49, 56, 22]`  
   ASCII: `7^0Z&[25]U:QR_[21][23]}[23]!2[16]?[24]18[22]`

### Matriz Transpuesta $23 \times 24$ (23 filas $\times$ 24 columnas de color):
1. **9 columnas Amarillas por fila:**  
   `[121, 118, 51, 67, 94, 86, 81, 86, 78, 107, 61, 99, 98, 78, 78, 86, 63, 61, 90, 54, 115, 71, 102]`  
   ASCII: `yv3C^VQVNk=cbNNV?=Z6sGf`
2. **15 columnas Azules por fila:**  
   `[205, 130, 200, 99, 141, 135, 133, 103, 109, 161, 111, 111, 105, 146, 123, 107, 100, 132, 125, 106, 162, 147, 204]`
3. **Diferencia (Azules $-$ Amarillas):**  
   `[84, 12, 149, 32, 47, 49, 52, 17, 31, 54, 50, 12, 7, 68, 45, 21, 37, 71, 35, 52, 47, 76, 102]`

---

## 7. Pruebas dentro de la Receta Cósmica Completa (765 Combinaciones = 9.180 Intentos)

Se evaluó el formato `[YBP] + 6108766549978798108108736759668 + [LW] + [YY]` sobre `ct_cosmic`, `salph_inner` y `ct_p32_trailing` (MD5/SHA256, directo y `hex(sha256)`), cruzando:
- `[YBP]`: `479484`, `18923148`, `31481892`, `18922348`, `1337555`, `199569`, `569199`, `199167211191`, `167199211191`, `768`, `1256`, `8004240`, `4240800`, `5040`, `210`
- `[LW]`: `ciaobellao`, `lastwordsbeforearchichoice`, `""`
- `[YY]`: `""`, `yinyang`, `cosmicduality`, y los mismos valores derivados de los 24 bloques.

**Resultado:** `0 Hits` (con validación estricta de PKCS#7 y legibilidad).
