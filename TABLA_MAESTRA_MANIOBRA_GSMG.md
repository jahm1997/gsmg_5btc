# TABLA MAESTRA Y DOSSIER DE MANIOBRA — PUZZLE GSMG.IO (5 BTC)

**Ubicación del Archivo:** `puzzles/gsmg_5btc/TABLA_MAESTRA_MANIOBRA_GSMG.md`  
**Dirección de Reclamo (Premio ~1.256 BTC):** `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`  
**Dirección de Halvings (~3.75 BTC):** `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa`  
**Fórmula de la Bóveda Final (`ct_cosmic.txt`):**
$$\mathbf{Passphrase} = \mathbf{yellowblueprimes} \cdot \mathbf{matrixsumlist} \cdot \mathbf{lastwordsbeforearchichoice} \cdot \mathbf{yinyang}$$

---

## 1. TABLA GENERAL DEL ESTADO DEL PUZZLE (FASES 0 A FINAL)

| Fase | Nombre | Entrada / Fuente | Salida Confirmada / Secreto | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **Fase 0** | **Génesis** | Imagen `puzzle.png` ($14 \times 14$ celdas) | Espiral antihoraria $\to$ `gsmg.io/theseedisplanted`<br>Sumas de filas/columnas $\to$ `matrixsumlist` | ✅ **100% Resuelta** |
| **Fase 1** | **The Warning** | Mosaicos rotos de imágenes | Canción de Logic $\to$ `theflowerblossomsthroughwhatseemstobeaconcretesurface` | ✅ **100% Resuelta** |
| **Fase 2** | **Mr. Robot** | `ct_phase2.txt` | Clave: `sha256("causality")`<br>Salida: 7 fragmentos concatenados $\to$ SHA-256 `1a57c572...` | ✅ **100% Resuelta** |
| **Fase 3** | **Free Will** | `ct_phase3.txt` | Clave: SHA-256 de Fase 2<br>Salida: `jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple` | ✅ **100% Resuelta** |
| **Fase 3.2** | **The Architect** | `ct_phase32.txt` | 1. Beaufort(`THEMATRIXHASYOU`) $\to$ Discurso del Arquitecto<br>2. VIC(`1,4`, `FUBCDORA.LETHINGKYMVPS.JQZXW`) $\to$ Mensaje M91 (*"HALF AND BETTER HALF"*)<br>3. Candado residual `p32_trailing` (80 B) | ⚠️ **Texto resuelto / Candado residual abierto** |
| **Puente** | **Decentraland** | Audio `puzzlepiece.mp3` en `-41,-17` | Espectrograma $\to$ `HASHTHETEXT`<br>$\text{SHA256}(\text{Textos + Addr}) = \mathbf{89727c59...}$ (URL SalPhaseIon) | ✅ **100% Resuelta** |
| **Fase 6A** | **SalPhaseIon** | `gsmg.io/89727c59...` | Candado `salph_inner` (80 B CT) que custodia **`yinyang`**<br>Bloques sin descifrar: `dbbi` (91 letras) y `faed` (570 letras) | 🎯 **Frente Activo Primario** |
| **Fase 6B** | **Cosmic Duality** | `ct_cosmic.txt` (1,328 B CT) | Contiene la clave privada WIF de Bitcoin de `1GSMG1JC...` | 🔒 **Bóveda Final Bloqueada** |

---

## 2. CATÁLOGO DE INGREDIENTES RESUELTOS: TODAS LAS FORMAS DE OBTENERLOS

### Ingrediente 1: `yellowblueprimes`
* **Definición:** El primer componente de la fórmula cósmica final.
* **Forma 1 (Directa desde las 24 Celdas Coloreadas de la Matriz Génesis):**
  - Mapeo 1 a 1 de las 24 celdas coloreadas (15 azules + 9 amarillas) contra los primeros 24 números primos: `[2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]`.
  - Celdas Amarillas (índices 5 y 19): `519`.
  - Celdas Azules (primos base $\{2, 3, 7, 11, 13, 17, 23\}$): `23711131723`.
  - Concatenación directa: **`51923711131723`** (implementado en `formulas/formula_6_yellowblueprimes_genesis.py`).
* **Forma 2 (Suma de Celdas de Color):**
  - Suma Amarillas: $5 + 19 = 24$.
  - Suma Azules: $2 + 3 + 7 + 11 + 13 + 17 + 23 = 76$.
  - Concatenación de sumas: **`2476`** (Suma combinada: $24 + 76 = \mathbf{100}$).
* **Forma 3 (Estructura de Gödel en `dbbi`):**
  - `dbbi` contiene 91 letras ($T_{13} = 91$) con factorización exacta $2^{67} \cdot 3^{28} \cdot 5^{18} \cdot 7^{10}$.
  - Los primos $\{5, 7\}$ (`e` y `g`, el lado amarillo) suman exactamente 28 letras, en perfecta simetría con el exponente de $3$ ($3^{28}$) y el alfabeto VIC.

### Ingrediente 2: `matrixsumlist`
* **Definición:** El segundo componente oficial de la fórmula de `cosmic.txt`.
* **Forma 1 (Directa desde la Matriz Génesis $14 \times 14$):**
  - Suma de 1s por fila (1 a 14): `6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9` $\to$ `610876654997879` (15 dígitos).
  - Suma de 1s por columna (1 a 14): `8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8` $\to$ `8108108736759668` (16 dígitos).
  - Concatenación fila + columna: **`6108766549978798108108736759668`** (31 dígitos decimales).
* **Forma 2 (Bloque binario `abba1` en SalPhaseIon):**
  - Cadena de 104 caracteres de solo `a` y `b`:
    `abbabbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabababbabbababbabbaaabbabaababbbaabbabbbabaa`
  - Mapeo $a=0, b=1 \to$ agrupado en 13 bytes de 8 bits $\to$ ASCII exacto: **`matrixsumlist`**.
* **Forma 3 (Directriz #2 del Creador - fefefe = 104):**
  - El creador asoció `"fefefe = 104 = 101 010"` a los 104 bits de este bloque y al concepto de *"zeroed out"*.
* **Forma 4 (Representación Entera e Información):**
  - $N_{\text{msl}} = 6108766549978798108108736759668$ equivale a 103 bits binarios (`0x4d1a7d41bab08bf2fbb0c50774`), exactamente 13 bytes en hex.

---

### Ingrediente 2: `lastwordsbeforearchichoice`
* **Definición:** El tercer componente oficial de la fórmula cósmica.
* **Forma 1 (Decodificación `encode_cfob` del bloque `agda` en SalPhaseIon):**
  - Bloque: `agdafaaoaheiecggchgicbbhcgbehefcoabiefdhhedbbcagbdaiiobbgbeadedde` (63 letras $a..i$ con 'o'=0).
  - Sustitución $a..i \to 1..9, o \to 0$:
    `174161018595377387932283725836301293648834223172419022725145445` (63 dígitos).
  - Conversión Base 10 $\to$ Base 16 (hexadecimal):
    `6c617374776f7264736265666f7265617263686963686f696365`
  - Hex a ASCII: **`lastwordsbeforearchichoice`** (26 caracteres).
* **Forma 2 (Semántica Narrativa del Discurso del Arquitecto en Fase 3.2):**
  - Justo antes de que Neo elija una de las dos puertas (*archichoice*), el Arquitecto concluye:
    *"...which will result in the extinction of the entireness of yourself self good luck never."*
  - Últimas palabras literales: **`yourselfselfgoodlucknever`** (25 letras).
* **Forma 3 (Variantes Léxicas de Cierre):**
  - `yourself self good luck never` (con espacios).
  - `goodlucknever` / `never` / `thesource`.

---

### Ingrediente 3: `thispassword`
* **Definición:** Etiqueta autorreferencial del creador en SalPhaseIon.
* **Forma 1 (Decodificación `encode_cfob` del bloque `cfob` en SalPhaseIon):**
  - Bloque: `cfobfdhgdobdgooiigdocdaofidh` (29 letras $a..i$ con 'o'=0).
  - Sustitución $a..i \to 1..9, o \to 0$:
    `36026487402470099740341006948` (29 dígitos).
  - Conversión Base 10 $\to$ Base 16 (hexadecimal):
    `7468697370617373776f7264`
  - Hex a ASCII: **`thispassword`** (12 caracteres).
* **Forma 2 (Instrucción Semántica):**
  - Actúa como etiqueta del bloque AES adyacente (`thispassword:` / `enter`).

---

### Ingrediente 4: `enter`
* **Definición:** El separador o delimitador central del blob AES `salph_inner`.
* **Forma 1 (Bloque binario incrustado entre Línea 1 y Línea 2 del AES):**
  - Cadena de 40 caracteres binarios $a/b$:
    `abbaabababbabbbaabbbababb...` $\to 5\text{ bytes} \to$ ASCII **`enter`**.
* **Forma 2 (Delimitador Físico):**
  - El byte `0x0A` (`\n`) que divide la Línea 1 (32 bytes CT) de la Línea 2 (48 bytes CT).

---

### Ingrediente 5: El Puente de Decentraland (`HASHTHETEXT` y `89727c59...`)
* **Definición:** El mecanismo de apertura de la URL secreta de SalPhaseIon.
* **Forma 1 (Audio-Esteganografía en Decentraland):**
  - En la parcela `-41, -17`, el archivo `puzzlepiece.mp3` contiene dos canales estéreo.
  - Al invertir la fase de un canal y mezclar a mono (L - R), el espectrograma (0-8 kHz) revela la palabra: **`HASHTHETEXT`**.
* **Forma 2 (La Cadena Maestra de Entrada):**
  - Hashear todo el texto visible de la imagen 0 + la dirección de Bitcoin (sin espacios ni `\n`):
    `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`
  - $\text{SHA-256}(\text{Cadena}) = \mathbf{89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32}$.
  - URL resultante: `gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`.

---

## 3. ESTADO Y AUDITORÍA COMPLETA DE `YINYANG` Y `SALPH_INNER`

### 3.1 La Ley del Monorraíl (Regla C7 / C22)
* **Principio:** `yinyang` **NO** es una palabra que se pueda adivinar con diccionarios.
* **Confirmación del Creador (@SoWut en Telegram):**
  - *"Is yinyang found after decoding an AES ciphertext? It's the next phase..."*
  - *"Breaking salphation should give the feeling of the phase's name..."*
  - *"When yinyang is reached, 2 hours max to claim the prize."*
* **Conclusión:** `yinyang` es el **texto plano encriptado dentro del candado `salph_inner`**. Desencriptar `salph_inner` es el único requisito para completar la fórmula cósmica.

### 3.2 Anatomía Criptográfica de `salph_inner`
* **Contenedor:** `ct_salphaseion.txt` (80 bytes de ciphertext = 5 bloques AES-CBC de 16 bytes).
* **Salt OpenSSL:** `3ab585348552415d`.
* **Estructura física dividida:**
  - Línea 1 Base64 (64 chars) = 32 bytes CT (2 bloques AES con salt `3ab585...`).
  - Delimitador central: `enter` (`\n`).
  - Línea 2 Base64 (64 chars) = 48 bytes CT (3 bloques AES).
* **Reinterpretación de Terminal CLI (`shabef anstoo`):**
  - Antes del AES: `shabef our first hint is your last command` $\to$ Clave de entrada a `salph_inner`.
  - Centro: `enter` $\to$ Ejecución en el terminal.
  - Después del AES: `> shabef anstoo` $\to$ Comando posterior: aplicar SHA-256 a la salida descifrada (`ans`) para producir la clave `yinyang` de la siguiente fase.

### 3.3 Hallazgos Matemáticos y Estructurales Descubiertos
1. **La Geometría 95 de `faed` (El Yin de la Matriz):**
   - En la Matriz Génesis $14 \times 14$ (196 celdas), hay 101 celdas de 1s (Yang) y **95 celdas de 0s (Yin)**.
   - El bloque `faed` tiene 570 letras:
     $$\frac{570\text{ letras}}{95\text{ celdas Yin}} = \mathbf{6.0\text{ letras exactas por celda Yin!}}$$
   - Mapeo directo: Bloques de 6 letras asociados a celdas amarillas (5 y 19) y a la "otra puerta" $\{1, 4, 21\}$.
2. **La Factorización Prima {2, 3, 5, 7} y Ausencia de Cero en `dbbi`:**
   - Ni en `dbbi` (91 letras) ni en `faed` (570 letras) existe el carácter `'o'` ($0$).
   - Todos los dígitos $1..9$ ($a..i$) son factorizables únicamente en primos $\{2, 3, 5, 7\}$.
   - Exponentes totales en `dbbi`: $2^{67} \times 3^{28} \times 5^{18} \times 7^{10}$ (Suma de exponentes = **123**).
   - Dicotomía exacta:
     - Lado Azul $\{2, 3\}$: letras $b, c, d, f, h, i$ $\to$ 60 letras.
     - Lado Amarillo $\{5, 7\}$: letras $e, g$ $\to$ **exactamente 28 letras** (igual al alfabeto VIC de 28 letras y a $e_3 = 28$).
     - Neutro: $a=1$ $\to$ 3 letras ($60 + 28 + 3 = 91$).
3. **Identidad de Magnitud de 91 Dígitos:**
   - $(N_{\text{agda}} \times N_{\text{cfob}})$ mide **exactamente 91 dígitos**, igual a $N_{\text{dbbi}}$, derivado de la suma de longitudes de 26 bytes + 12 bytes = 38 bytes ($\approx 91.5$ dígitos).

### 3.4 Vectores Evaluados y Descartados (Libro de Fallos §69 a §81)
* **Exp 215-218:** Fórmulas inversas de `encode_cfob`, hashes decimales, trits de Trifid ($3 \times 3 \times 3$) y términos de ajedrez.
* **Exp 219-220:** Straddling Checkerboard en Base 9 con prefijos $\{b, d\}$ (65 tokens / 17 símbolos) y frecuencias ETAOIN.
* **Exp 221-222:** Sustitución de primos binarios $\{b,c,e,g\}=1$, decodificación con máscara 101010 y "otra puerta" $\{1, 4, 21\}$.
* **Exp 223:** Desacoplamiento por mitades de `salph_inner` (Línea 1 = 32B, Línea 2 = 48B).
* **Exp 224:** Sumas complementarias Yin del tablero ($95$ ceros $\to$ suma `846788...`).
* **Exp 225:** Enmascaramiento de `dbbi` con los 104 bits de `abba1`, pipes de Linux y auditoría del falso positivo de padding `0x01` en `salph`.
* **Exp 226:** Aritmética de 91 dígitos ($|N_{\text{dbbi}} - \text{Prod}|$, XOR, divmod) y barrido de 531 "First Hints".
* **Exp 227:** Composición $\text{SHA256}(\text{Beaufort}(T, K))$ (5,052 candidatos), productos de Gödel y polialfabético en Base 9.
* **Exp 228:** Sad Board (28), geometría triangular $T_{13}=91$ de `dbbi` (columnas y diagonales) y espiral de 95 ceros de `faed` certificado (corrección crítica `hiicig`).
* **Exp 229:** Descifrado cruzado de `dbbi` y `faed` (mod 9 y mod 26) con claves de variables hermanas de SalPhaseIon y 730 combinaciones cruzadas de tokens para `salph_inner`.



### 3.5 Vectores Recientes 100% Descartados (Libro de Fallos §82 a §94)
* **Exp 230:** Tokens de `dbbi` con straddlers $\{b, e\}$ (63 tokens).
* **Exp 231-233, 237, 239:** Partición de la "salchicha" `DIFF_FWD = (dbbi - M91) mod 26` (`head_21`, `youwon`, `tail_64`). **DESCARTADO OFICIALMENTE**: El autor declaró textualmente en Telegram (Msg #70307) que la aparición de `youwon` y la numerología $\{1, 4, 21\}$ de VIC fue una pura coincidencia (*"Pfff. Coincidence."*).
* **Exp 234, 237:** Sumas con offset sobre matrices $7 \times 13$ y $13 \times 7$, transposiciones espaciales sobre la matriz Génesis $14 \times 14$ y extracciones en celdas de color.
* **Exp 235-236:** El puente de 104 dígitos VIC de `tail_64` cruzado con los 104 bits de `abba1`.
* **Exp 238:** Barrido exhaustivo de las $9! = 362,880$ permutaciones en Base-9 (directas y con máscaras XOR / modulares contra las claves conocidas).
* **Exp 239:** Straddling Checkerboard de 120 combinaciones $C(9,2)$ y $C(9,3)$, lecturas 8x8 de `tail_64` y rotaciones de $M_{91}$.
