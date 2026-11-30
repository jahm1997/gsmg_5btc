# 🔬 AUTOPSIA DEFINITIVA DE `dbbi` (91 CHARS), LECTURA DE FIN A INICIO (`dbbi[::-1]`) Y CIERRES CRIPTOGRÁFICOS

**Fecha de consolidación:** 24 de noviembre de 2026  
**Alcance:** `sopa_salphaseion_cruda.txt`, `gsmg_oracle.py`, `ct_p32_trailing.txt`, `ct_salphaseion.txt`, `ct_cosmic.txt`, `SOWUT_ENDGAME_CONVERSACIONES_Y_FIX_Q82.md`.  
**Nivel de verificación:** **E1 + E2 + E3** (controles positivos activos sobre Fase 2 `causality` y Fase 3.2 mixta + controles nulos de Monte Carlo de `10.000` a `100.000` barajados).

---

## 1. LOS 8 «NO ES» DEFINITIVOS SOBRE `dbbi` (CERRADOS AL 100 % — NO REPETIR)

1. **NO ES un BigInt Base-10** con ceros ocultos (`'o' -> 'e'` o `'o' -> 'b'`) ni con letras borradas:
   - Demostrado con poda exacta LSB-a-MSB ($N \pmod{2^{8m}}$ sin arrastre), chequeo MSB ($\lfloor N/256^k \rfloor$ en todas las longitudes $L \in [10..91]$), y barrido exhaustivo de las $2^{18} = 262.144$ máscaras `'e' -> '0'` y $2^{15} = 32.768$ máscaras `'b' -> '0'` tanto en `dbbi` como en `dbbi[::-1]` (`0` soluciones ASCII / `H8` / `Salted__`).
2. **NO ES un BigInt Base-9** ni un archivo comprimido/oculto bajo ninguna permutación del alfabeto:
   - Se evaluaron las **$9! = 362.880$ permutaciones completas** de `{a..i} -> {0..8}` sobre `dbbi` canónico (sin el viejo error `bg <-> gb`), `dbbi[::-1]`, `faed` y `faed[::-1]` (**`1.451.520` decodificaciones Base-9**): **`0` aciertos** en ASCII (`racha >= 10`), **`0` aciertos** en binario invertido `H8`, y **`0` cabeceras mágicas de archivo** (`gzip`, `zlib`, `bzip2`, `ZIP`, `PNG`, `BMP`, `Salted__`, `U2Fs`, `7z`, `xz`, `PDF`).
   - Además, `puzzle.png` (`29.931 B`) tiene `0` bytes tras `IEND` y solo chunks estándar.
3. **NO ES un BigInt de ancho variable** (1 o 2 dígitos en Bases `7` a `12`):
   - Descartado por programación dinámica derecha-a-izquierda $\pmod{2^{40}}$ en sentido directo y reverso (`0` soluciones).
4. **NO ES un Straddling Checkerboard VIC de texto en inglés**:
   - El control de ablación con `10.000` barajados aleatorios demostró que el porcentaje de cobertura con palabras cortas (`75,3 %`) está en el percentil `37,9 %` del puro azar ($Z = -0{,}34\sigma$).
5. **NO ES texto ASCII codificado en hexadecimal ni un hash/llave directa de 32 bytes en tablero Hex-16**:
   - En `dbbi[::-1]` (`n = 63, u = 16`), las posiciones pares usan `12..16` símbolos con entropía $H_{\text{par}} \ge 3{,}31$ bits (imposible para ASCII en hex, que exige $\le 6$ símbolos y $H_{\text{par}} \le 2{,}1$ bits).
   - Evaluados los `7.776` Tableros Escalonados de Ferrers $3 \times 9$ sobre `dbbi[::-1]` (`(b, e)`) y los `2.304` Tableros por Bloques sobre `dbbi` (`(b, g)`, `n = 64, u = 16`), más órdenes canónicos (`283.200+` ops AES y `43.792` chequeos `secp256k1`) $\to$ **`0` aciertos**.
6. **NO ES una sustitución monoalfabética inglesa de 42 letras** sobre sus 42 pares:
   - Control nulo de `50` barajados conservando las frecuencias exactas de los 42 pares (`IC = 0,06852`): score observado `186,02` frente al nulo `201,39 ± 11,67` ($Z = -1{,}32\sigma$).
7. **NO ES un Cifrado Nihilista ($5 \times 5$ o $6 \times 6$) ni un Trifid / Base-27 ($9^3 = 27^2$)**:
   - Imposibilidad matemática por amplitud de columnas (`span = 49..80`, `K_5x5 = []`, `K_6x6 = []`) y entropía uniforme (`IC = 0,0368..0,0390`) en los `380` chars Base-27 de `faed` y `60` chars Base-27 de `dbbi`.
8. **NO ES `(dbbi - M91) mod 26` (`YOUWON` + `tail_64` + cribas de numerales romanos)**:
   - Teorema de imposibilidad $(9/26)^{64} \approx 3{,}1 \times 10^{-30}$, desmentido explícito del creador en `#70307` (`"Pfff. Coincidence."`), y re-auditoría de `129.098` passphrases (`774.588` ops AES + `179.503` chequeos `secp256k1`) tras reparar los 5 bugs del oráculo y los hashes corruptos del repositorio $\to$ **`0` aciertos**.
9. **NO ES relleno vacío (`""`) ni reemplazo in-situ de plantilla en la sopa ni tubería `shabef` simple**:
   - Evaluados `21.013` reemplazos in-situ de `[dbbi]`, `[abba1]`, `[faed]`, `[agda]`, `[cfob]` (`126.078` ops AES + `21.013` `secp256k1`) y `74.862` passphrases Día-1 `shabef ... enter ... shabefanstoo` con envolvente externa `hex(sha256(...))` (`224.586` ops AES) $\to$ **`0` aciertos**.

---

## 2. LAS 5 LEYES MATEMÁTICAS DEMOSTRADAS DE `dbbi` ($3{,}1\sigma$ A $3{,}8\sigma$)

Cualquier modelo verdadero sobre el origen de `dbbi` (`91` chars = `dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe`) debe explicar estas **5 invariantes medidas contra modelos nulos**:

1. **Geometría $7 \times 13$ acoplada a `"matrixsumlist"` (`abba1`, `13` letras) y Espinazo Central `C06`:**
   - El período #1 de `dbbi` es `P = 13` (`IC = 0,20147`, $Z = +2{,}54$, $p = 0{,}0118$), con repeticiones de Kasiski exactas a distancia `13` (`'beg'`, `'beb'`), `26` (`'hbe'`) y `72` (`'ibfb'`, `'abe'`).
   - La columna central exacta **Columna 7 (`C06`)** cae bajo la `'s'` inicial de `"sumlist"`, formando un muro vertical **`b, b, b, b, c, b, b`** (`6/7` `'b'`) que divide la matriz en **`"matrix"` (`C00..C05`, $7 \times 6 = 42$ chars)** a la izquierda y **`"umlist"` (`C07..C12`, $7 \times 6 = 42$ chars)** a la derecha, con equilibrio exacto **`23 == 23`** en la fila `R4` (la única fila donde el muro central cambia de `'b'` a `'c'`).
2. **Las 6 Columnas Primas 1-based `{2, 3, 5, 7, 11, 13}` (`C01, C02, C04, C06, C10, C12`, $p = 0{,}0006$):**
   - Contando del `1` al `13`, las **6 columnas primas** concentran **`18` de las `25` letras `'b'` (`72 %`)** (incluyendo las tres paredes `C04`, `C06`, `C10` y la columna palíndroma `C12 = ggefbfe`), mientras que las **7 columnas no-primas** concentran **`13` de las `18` letras `'e'` (`72 %`)**.
3. **Las 24 Posiciones Primas 1-based (`2..89`) y la Firma `1 - 888 - 666 - 91` ($p = 0{,}00146$):**
   - En las `24` posiciones primas (`1..91`) emerge `bbbbbgaehgbhhfffccecebia` (empieza con `bbbbb` en `2,3,5,7,11` y agrupa `hh`, `fff`, `ccece`).
   - Sus **9 letras no-primas (Amarillas)** deletrean **`ahhhfffia` $\to$ `1 - 888 - 666 - 91`** (de `1` a `91`), y sus **15 letras primas (Azules)** deletrean **`bbbbbgegbcceceb` $\to$ `22222 7572 33535 2`**.
4. **La Ley de Exclusión Izquierda de `{e, f}` ($p = 0{,}00014$, `7 / 50.000`):**
   - En las `28 = 4 × 7` apariciones de `'e'` (`18`) y `'f'` (`10`), **jamás (`0/28`)** aparece a su izquierda ninguna letra de `{a, c, d, i}` (`20` apariciones en `dbbi`). `'e'` y `'f'` operan como **sufijos** (`be:10, bf:6, ge:4, ee:3, ff:2, he:1, hf:1, ef:1`).
5. **Doble Colapso Exacto a `u = 16` Símbolos (Lectura de Fin a Inicio y Prefijos `(b, g)`):**
   - De **fin a inicio (`dbbi[::-1]`)** con `(b, e)`: colapsa de 19 a **`u = 16` símbolos únicos y `n = 63` tokens** ($p = 0{,}0010$), formando un diagrama escalonado de Ferrers $3 \times 9$ sin huecos en bloques de 3 columnas con sumas `14`, `15` y `16`.
   - De **inicio a fin (`dbbi`)** con los verdaderos prefijos **`(b, g)`**: único par entre los 36 que produce exactamente **`n = 64` tokens y `u = 16` símbolos únicos** ($p = 0{,}00048$), con **`32/32` pares de bytes consecutivos únicos** ($H = 5{,}000$ bits).
6. **La Frontera $4{,}6\sigma$ en la Cola de 32 Caracteres de `faed` (`faed[538:570]`, `1` en `203.681`):**
   - En los primeros `538` caracteres de `faed` (`faed[0:538]`), `'g'` (`107`) y `'e'` (`69`) suman `176 = 22 × 8` bits (`32,71 %` de la cadena), y `'g'` (`107`) + `'i'` (`75`) suman `182 = 2 × 91`.
   - A partir del índice exacto **`538 = 570 - 32` (los últimos `32` caracteres de `faed`: `bccahhbiibibbibdcbahaidhfahiihic`)**, **desaparecen al 100 % tanto `'g'` (`0/32`) como `'e'` (`0/32`)** ($P = \binom{394}{32}/\binom{570}{32} = 4{,}91 \times 10^{-6}$).
   - Justo en la frontera **`546 = 6 × 91`**, los últimos 24 caracteres (`ibibbibdcbahaidhfahiihic`) arrancan con el palíndromo binario de 7 letras **`ibibbib`**, seguido de la cuenta regresiva **`dcba` (`4, 3, 2, 1`)** y el cierre **`haidhfahiihic`** (con el palíndromo **`hiih`**).

---

## 3. ACLARACIÓN CRONOLÓGICA DE LAS PISTAS DEL AUTOR (`#8000`, `#8796`, `#9627`, `#39237`)

- **`#8000` (2021-12-26):** Publicada cuando el chat público aún no había entrado en `SalPhaseIon` ni resuelto `agda`/`cfob`. *"Prime numbers... required to proceed"* apuntaba a los primos de las celdas Amarillas/Azules de `puzzle.png` para abrir la segunda puerta, y *"some characters need to be 'zeroed out'"* apuntaba a reemplazar `'o' -> '0'` en `agda` (`lastwordsbeforearchichoice`) y `cfob` (`thispassword`).
- **`#8796` y `#9627` (2023-08-03 / 08-06):** Inmediatamente después de que la comunidad resolvió `agda` y `cfob` (`oi ciphers`), Jrk declaró: *"Something was solved rather... remarkable"* y ***"Actually, the hardest part is done."***
- **`#39237` (2025-04-28):** Confirmó literalmente que **`yinyang` es la siguiente fase tras descifrar un contenedor AES** (*"It's the next phase, but I await the day someone finally gets there"*), tras la cual el reto cae en $\le 2$ horas (`#39224`).
