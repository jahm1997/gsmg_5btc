# TRAMO FINAL DEL MAPA (`EXP 548` – `EXP 631`) Y AUDITORÍA NULA / ISOMORFISMOS DE `dbbi`

Regla aplicada: **CERO barridos AES**.


---

## TAREA 2: CONTROL NULO DE MUROS `'b'` Y BÚSQUEDA DE ISOMORFISMOS (`dbbi` 42 Y 49)

### 2.1 Control Nulo Condicionado a los Muros de `'b'` (10.000 permutaciones intra-columna)

Cada simulación permuta independientemente las 7 letras dentro de cada columna `C00..C12`, preservando intactos los muros verticales de `'b'` en `C00`, `C04`, `C06`, `C10`:

| Régimen de alineación | `IC` observado | Media nula | Desv. Est. | P95 | P99 | Máx nulo | `Z-score` | `p-valor (IC >= obs)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Corte antiguo (`C00..C11` en todas las filas) | `0.05343` | `0.03837` | `0.00710` | `0.05110` | `0.05807` | `0.07201` | **+2.12** | `0.0258` |
| Alineación fija `(F5=C10, F6=C10)` | `0.06852` | `0.03623` | `0.00805` | `0.05110` | `0.05923` | `0.08014` | **+4.01** | `0.0024` |
| Máximo tras elegir `(F5, F6) ∈ {8,10,12}²` | `0.06852` | `0.04053` | `0.00788` | `0.05459` | `0.06272` | `0.08130` | **+3.55** | `0.0042` |

- **Conteo de `(be + bf)` en 42 pares (observado = 15):** Media nula bajo `(F5=C10, F6=C10)` = `9.78` (máx `15`, `p(>=15)=0.0013`) · Máximo de 9 elecciones = `10.45` (máx `16`, `p(>=15)=0.0026`).

### 2.2 Búsqueda Exacta y Parcial (`>= 75%`) de Isomorfismos en el Corpus del Puzzle

- **Corpus escaneado:** `architect_alpha` (1,539 chars), `M91` (91 chars), `fases_1_32_alpha` (200 chars), `texto_cosmic_spaced` (338,642 chars), `texto_cosmic_alpha` (265,725 chars), `walkthrough_spaced` (176,997 chars), `walkthrough_alpha` (118,280 chars)
- **Isomorfismos exactos (100% biyección):** **0**
- **Coincidencias parciales con asignación óptima 1-a-1 `>= 75%`:** **0**
  - *(Ninguna ventana de 42 o 49 caracteres en todo el corpus alcanza el 75% de coincidencia isomórfica 1-a-1).*

---

## TAREA 1: EXTRACCIÓN ÍNTEGRA DE `MAPA_GSMG.html` (`EXP 548` HASTA `EXP 631`)

**EXP 548 · Autopsia Comparativa `dbbi` vs `faed` vs
    `agda`, Desclave Periódico mod 9/10 + SC y Transposición `7×13` —
    [SEÑAL ESTRUCTURAL NO-BASE10]**
  
Comparación directa: `agda(63)` es uniforme Base-10
    (`IoC=0.09882`); `faed(570)` tiene 9 símbolos (`IoC=0.11809`, mejor periodo
    `14`); `dbbi(91)` tiene 9 símbolos (`IoC=0.15092`, mejor periodo
    `13` con `IC=0.2015`, `b=25`, `e=18`). La ausencia total de
    `'o'` en `dbbi` y `faed` demuestra matemáticamente
    (`p<10^-26`) que no son enteros Base-10 crudos. Desclave periódico (14 claves GSMG × mod
    9/10 × add/sub/beaufort) seguido de SC y transposición columnar 13 con `matrixsumlist`
    → `pairs45 uniq=29-31` (`IoC=0.0222-0.0232`). Script:
    `test_exp548_dbbi_period13_sc_and_pairs42_autopsy.py`.
  

  **EXP 549 · Ablación de Clave Período-13 (`R_i - R_0 mod 9`),
    IoC por Columna y SA sobre `pairs42` — [0 SALIDAS INGLESAS]**
  
IoCs por columna (`0..12`):
    `[0.143, 0.048, 0.095, 0.048, 0.476, 0.095, 0.714, 0.143, 0.095, 0.143, 0.286, 0.19, 0.143]`. Como
    cualquier desplazamiento periódico mod 9 preserva el IoC de columna, los picos en `C04 (0.476)`,
    `C06 (0.714)` y `C10 (0.286)` son invariantes del texto original. Simulated Annealing (10
    corridas × 20.000 pasos, control positivo `99.30`) sobre `pairs42` (`42`
    tokens, `24` únicos, `IoC=0.05343`) dio máximo `84.10` (ruido).
    Script: `test_exp549_dbbi_7x13_row_diffs_and_pairs42_sa.py`.
  

  **EXP 550 · 28 Lecturas Geométricas (`7×13` y
    `13×7`) × Base-9/Base-10 × 24 Pads XOR (`SHA-256`) + `SECP256K1`
    — [0 HITS EN 168 FLUJOS]**
  
Con control positivo verificado (32 bytes XOR
    `sha256('matrixsumlist')` en Base-9 recuperado al 100%), se probaron 28 recorridos geométricos
    (fila, columna, bustrofedon, espiral CW/CCW, diagonal y reversos) × Base-9/Base-10 × 24 pads XOR (claves
    GSMG y sus SHA-256) y chequeo `secp256k1` en todas las ventanas de 32 bytes = `168` flujos
    → `0 hits`. Script: `test_exp550_dbbi_grid_readings_base9_10_xor_sha256.py`.
  

  **EXP 551 · Combinación Oficial Telegram (`zeroed out` en Primos +
    Máscara Génesis `14×14` + 28 Reindexados
    `7×13`/`13×7`) — [0 HITS EN 4.256
      EVALUACIONES]**
  
Con control positivo verificado (recuperación exacta de 37 bytes tras
    `zero-out` en índices primos), se combinaron las 28 lecturas geométricas
    (`7×13` y `13×7`) × 19 máscaras `zero-out` (primos
    0/1-based, compuestos, bits Génesis fila/espiral CCW, dígitos primos `{b,c,e,g}`, no primos
    `{a,d,f,h,i}`, cada letra `a..i` y `primo & 'b'`) × 4 mapeos de
    dígitos × 2 sentidos = `4.256` evaluaciones (ASCII + `secp256k1`) →
    `0 hits`. Script: `test_exp551_dbbi_zero_out_primes_matrix_and_grid_reindex.py`.
  

  **EXP 552 · `dbbi` (`91` chars): `mod 2..14`, Base
    `9..14`, `-1`, Reverso, `BOARD_14` (`14×14`), Claves GSMG y
    Ablación `C04/C06/C10` (`rem7x10`) — [0 HITS EN
      22.782 AES + 2.776 MOD/BASE/BOARD14]**
  
Controles positivos verificados (`gsmg_oracle` Fase 2 racha=648,
    Base-11/`-1`/reverso, Straddling Checkerboard SA inglés=119.80). Métricas estructurales de
    `dbbi`: `IoC=0.15092`, `lag13_IC=0.20513`,
    `7×13 col_IoC_mean=0.20147`; columnas `C04/C06/C10='bbbbbeibbbbcbbbbhbbia'`
    (`IoC=0.50476`, `15/21 'b'`, excepciones `'eichia'`) vs `rem7x10`
    (`70` chars, `IoC=0.13375`, `col_IoC_mean=0.11429`); pico
    `{b,e,h} ≡ 2 (mod 3)` = `51/91` (`56.04%`, `b=25, e=18, h=8`).
    Barrido `mod 2..14` + Base `9..14` + `-1` + reverso + operadores
    `BOARD_14` BE/LE (`2.776` evals),
    `dbbi × (matrixsumlist / 6108766549978798108108736759668 / lastwordsbeforearchichoice / thispassword)`
    en `mod 2..14` sobre `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic`
    (`sha256+md5`, `18.048` evals AES), tokenización Straddling Checkerboard
    `('b','e')` sobre `rem7x10` (`49-51` tokens, `IoC=0.05551..0.06196`, SA
    máx `80.60`) y máscaras/claves `'eichia'` (`4.734` evals AES) →
    `0 hits`. Script: `test_exp552_dbbi_mod1_14_board14_mod3_and_ablation.py`.
  

  **EXP 553 · `dbbi` `7×9` (`b*`,`e*`)
    con `'be'=ESPACIO`, Control Monte Carlo (`5.000` shuffles), Ablación `'b'`
    en `7×13` y Delimitadores `4|3|3|3` — [0 HITS EN
      1.128 AES + 106 BYTE EVALS]**
  
Controles positivos verificados (`gsmg_oracle` Fase 2 racha=648,
    Quadgram SA `7×9` con `'be'`=espacio recuperando `50/63` chars exactos,
    `score=-101.60`). Tokenización `(b,e)` de `dbbi`: `63` tokens
    (`19` únicos, `IoC=0.06708`, `9` espacios `'be'`), longitudes por
    fila `7×9` = `[13, 13, 15, 12, 11, 14, 13]`, y conteo fila-a-fila en
    `7×13` (`R0,R1,R3,R5,R6=9`, `R2=8+e`, `R4=11+b`). Monte Carlo
    `5.000` shuffles: `P(len==63)=0.2106`, `P(IoC≥0.06708)=0.0542`; ablación
    `'b'` en `7×13` confirma `C06='b'` en `6/7` filas (incluso
    `R2/R5` fuera de fase), `C04=5/7`, `C10=4/7`. Quadgram SA
    (`quadgrams_generated.tsv`) sobre 6 lecturas de `7×9` (`row_major`,
    `col_major`, `boustro_col` y reversos, `score=-223.35..-199.79`) + proyecciones
    binarias `13×7` de 7 bits + registros fijos `7×13` (`4|3|3|3` y
    delimitadores/máscaras `C04/C06/C10`) sobre `ct_salphaseion`,
    `ct_p32_trailing` y `ct_cosmic` (`1.128` AES evals + `106` byte evals)
    → `0 hits`. Script: `test_exp553_dbbi_7x9_be_space_montecarlo_and_7x13_delimiters.py`.
  

  **EXP 554 · `dbbi` `7×13` (`R0..R6`) &
    `13×7` (`C0..C12`): Máscaras Exhaustivas de Ceros
    (`213`/`27`), `1..3` Inserciones de Cero y Shifts
    `mod 10`/`mod 9` en Base-10 y Base-9 — [0 HITS EN 10.524
      AES EVALS]**
  
Controles positivos verificados (`gsmg_oracle` Fase 2
    racha=`648`, máscara de cero en fila Base-9 recuperando `'delta'`, inserción de
    3 ceros en columna de 7 chars Base-10 recuperando `'aauh'`). Escaneo exhaustivo sobre `dbbi`
    (`91` chars): `542` hits alfanuméricos (5–6 bytes máscaras / 5–7
    bytes inserciones) en `R0..R6` (solo `R1` con `6` minúsculas
    `a..z` ej. `'tkgzs'` en `shift+=7 mod 10` máscara
    `[0,2,3,4,9,10,11]` y `R4` con `2` minúsculas
    `'uubqx'`/`'xqbuu'`; `full_7row_cfgs=0`) y `858` hits (3 bytes
    máscaras / 3–5 bytes inserciones) en `C0..C12` (minúsculas en `C00` incl.
    `'sybk'`, `C02`, `C07` `'sxyf'`, `C08`, `C12`).
    `877` passphrases únicas evaluadas (`raw` y `sha256hex`,
    `sha256`/`md5`, incl. ensamblajes cruzados por fila/config) contra
    `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` (`10.524` AES evals)
    → `0 hits`. Script: `test_exp554_dbbi_row_col_zero_masks_base9_10_oracle.py`.
  

  **EXP 555 · `dbbi` (`91` chars): Corrección de Corte
    `pairs42` en `R5/R6` (`C10` suelto, `22` pares únicos,
    `IoC=0.068525`), Matriz `7×7` (`49` celdas vs Génesis), SA +
    Polybius/Nihilist/Bifid (`ggefbia`) y Base 8/9/10 — [0 HITS EN 7.056
      AES EVALS]**
  
Controles positivos verificados (`gsmg_oracle` Fase 3.2
    racha=`447`, Quadgram SA 42 chars `score=-69.34` / `28/42` exactos, roundtrip Base
    8/9/10 100%). Al corregir la extracción en `R5/R6` (letra suelta en `C10` en lugar de
    `C12`), los `42` pares pasan de `24` únicos (`IoC=0.053426`) a
    `22` únicos (`be=9, bf=6, ge=3, db=2, bi=2, bh=2, cc=2, ee=2`,
    `IoC=0.068525`, col-5 `IoC=0.3333`) con `7` letras sueltas `'ggefbia'`
    (`[7,7,5,6,2,9,1]`). (A) Quadgram SA (6 lecturas `7×6` × 4 modos incl.
    `be`=espacio y `bf`=vocal, máx `-98.05`) + Polybius/Nihilist/Bifid con
    `ggefbia`; (B) Matriz `7×7` (`b9_0`): `in_row_natural`
    (`csums=[220,345,179,99,284,131,49]`, `diag=(163,179)`) y `canonical`
    (`csums=[220,345,179,99,284,150,30]`, `diag=(156,179)`), comparación con las
    `49` celdas `(r-c)%4==3` de `GENESIS_14X14` (`21` unos / `28`
    ceros; paridad `25/49` y `23/49`) y decodificación ASCII char-by-char en Base 8/9/10
    (`7×7`, `7×13`, `13×7` y `84` pares); (C)
    `1.176` passphrases únicas evaluadas en `gsmg_oracle.py` contra
    `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` (`7.056` evals AES en
    42,84s) → `0 hits` (`0` SECP256K1). Script:
    `test_exp555_dbbi_aligned_42pairs_7x7_matrix_and_char_by_char.py`.
  

  **EXP 556 · `dbbi` (`91` chars): Extracción
    `clean70` (`2×5` chars/fila, muros reales `R0..R4` `C10` /
    `R5..R6` `C11` + 4 variantes `b`-exactas `R4`), `35` pares
    (`7×5`), `14×5` Bacon/Baudot/Génesis y BigInt B9/B10 — [0 HITS EN 8.316 AES EVALS]**
  
Controles positivos verificados (`gsmg_oracle` Fase 2
    racha=`648`, Fase 3.2 racha=`447`, Quadgram SA 35 chars `score=-52.81` /
    `25/35` exactos, roundtrip 5-bit Bacon `14×5` y BigInt Base-10 70d→29B). Al quitar
    los 3 muros reales por fila (`(C04,C06,C10)` en `R0..R4` y `(C04,C06,C11)` en
    `R5..R6`), `'b'` cae de `25/91` a `8/70` (`11,43%` ≈
    `1/9`) en `clean70` canónico (`IoC=0.12878`, `col_IoC=0.10952`,
    `row_IoC=0.14603`) y a `5/70` en las 4 variantes `b`-exactas
    (`R2=(4,6,7)`, `R6=(0,6,11)`, `R4∈{3410,3412,31012,41012}`). (A)
    `35` pares (`IoC=0.02185`, `26` únicos), Quadgram SA, Polybius
    `3×3`, Bifid y Trifid (`140` trits / `23` trigramas); (B) `14`
    bloques de 5 chars: 5-bit Bacon/Baudot (`parity_0`, `primes_bceg`, umbrales),
    sumas/productos/`b9_blk` vs `GENESIS_14X14` (intercalado y por mitades), y BigInt
    Base-9/Base-10 (`b9_0` `28B` `0x14ba1942`, `b10_0` `29B`
    `0x73ac9d31`, `b9_1_poly` `28B` `0x1c2a0266`, `b10_1`
    `29B` `0x9ce33eaf`, por mitad/fila/bloque); (C) `1.386` passphrases únicas
    evaluadas en `gsmg_oracle.py` contra `ct_salphaseion`, `ct_p32_trailing` y
    `ct_cosmic` (`8.316` evals AES en 26,77s) → `0 hits` (`0`
    SECP256K1). Script: `test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5.py`.
  

  **EXP 557 · `dbbi` (`91` chars): Split Primos
    `{b,c,e,g}` (`61`/`42`/`40`) vs Compuestos `{a,d,f,h,i}`
    (`30`/`28`/`30`), Polybius/Bifid `5×5`, `4×4`
    Bit-Packed, RLE (`31`/`62`) y Ablación IoC — [0 HITS
      EN 10.152 AES EVALS]**
  
Controles positivos verificados (`gsmg_oracle` Fase 2
    racha=`648`, Fase 3.2 racha=`447`, Polybius `5×5` `p=1` &
    Bifid `p=5` → `SALPHASEIONKEYX`, `4×4` primo 15B
    `GSMG_PRIME_KEY!` & 12c 7-bit `PRIME84BITS!`, y RLE `31` runs exacto). (A)
    Compuestos `{a,d,f,h,i}` (`dbbi` `30`, `clean70` `28`,
    `row_rev_30`, y 4 variantes `b_exact_R4_*` idénticas a `dbbi30`):
    `8` lecturas × Bifid `p=1..15`/`14` × `17` claves ×
    `J/Q` × `120` perms + SA `5×5` restringido (máx
    `-39.18` `EVIDETRATIONSU` en `clean70_28`; `-43.16`
    `RATESTINCINFORM` en `row_rev_30`; `-44.42` `RPROVIDERANTELS` en
    `dbbi30`); (B) Primos `{b,c,e,g}`: `40` drop-1 `60`-char ×
    `24` perms (15×8-bit ASCII=`0`, 24×5-bit Bacon `exact=6`,
    20×6-bit Base64=`0`, 40× `30` pares `4×4` SA
    `-120.86`), `clean70` `42` (12×7-bit=`0`, 21 pares SA
    `-69.28`) y 4 `b_exact_R4_*` `40` (10B ASCII=`0`, 20 pares SA
    `-68.48`); (C) Ablación IoC exacta (`0.068525` vs `0.021849`), RLE
    (`31` runs primos `sum=61` / `62` compuestos `sum=30` en
    A0Z25/A1Z26/BigInt), Morse (`b=.`/`e=-` y rev), ternario, `15` palíndromos
    lag-2 (`ifebegbeacffbie` / `bbbegeebbcbbfge`) y reversas `dbbi[::-1]` /
    `7×13`; (D) `1.692` passphrases únicas (`283` base) evaluadas en
    `gsmg_oracle.py` contra `ct_salphaseion`, `ct_p32_trailing` y
    `ct_cosmic` (`10.152` evals AES en 32,57s) → `0 hits` (`0`
    SECP256K1). Script: `test_exp557_dbbi_prime_composite_split_polybius5x5_and_4x4.py`.
  

  **EXP 558 · `dbbi` (`91`) + `abba1` (`104`
    bits = `matrixsumlist`): `512` Particiones Homofónicas `7`-bit, Shifts
    Columnares `mod 9` y Alineamiento Columna `C04/C10='i'` & `C06/C11='s'` —
    [0 HITS EN 10.224 AES EVALS]**
  
Controles positivos (`gsmg_oracle` Fase 2 racha=`648`,
    Fase 3.2 racha=`447`, roundtrip `512`/`7-bit` Subtarea A →
    `salphaseionxy` rango #1 quadgram `-60.00`, y roundtrip XOR `ord(msl[c])` Subtarea
    B) y controles de ablación (permutación de columnas `seed=42` rompe
    `C04=C10='b'` `4/7→0/7` y `(C06-C11)%9==6` `4/7→2/7`; mezcla
    balanceada `104` bits rompe `matrixsumlist` y acoplamiento `ascii7`) 100%
    verificados. (A) Barrido exhaustivo de `29=512` particiones × `18` lecturas
    × `MSB/LSB` sobre `40` grids únicos (crudo + shifts `mod 9`
    `sub/add/beau` 0-based/1-based con `msl_a0/a1/asc` y `GENESIS_14X14`
    `rsums/csums`): `16.398` imprimibles (`32..126`), `18`
    alfanuméricos, `0` `a..z`; (B) Métricas estructurales de alineamiento
    (`(C06-C11)%9=[6,6,3,6,6,0,0]`, `7/7` múltiplos de `3`
    `p=0.00046`, `eq6=4/7` `p=0.00404`; `(C04-C10)%9=[0,0,3,0,0,5,8]`,
    `eq0=4/7` `p=0.00404`; `P_comb({4,10}=i,{6,11}=s)=1/4290=0.000233`), barrido
    `512` × operadores `msl` (`xor/sub/add` × `ord/a0/a1`:
    `438` imprimibles, `31` alnum, `4` `a..z`) y acoplamiento celda a celda
    con `abba1` (`ascii7` y `trans7` XOR binario: `1.212` imprimibles,
    `2` `a..z`; `mod 9` previo a `512`: `3.900` imprimibles,
    `0` `a..z`); (C) `198` candidatos base (+reversos) → `1.704`
    passphrases únicas evaluadas en `gsmg_oracle.py` contra `ct_salphaseion`,
    `ct_p32_trailing` y `ct_cosmic` (`10.224` evals AES en 37,50s) →
    `0 hits` (`0` SECP256K1). Script:
    `test_exp558_dbbi_512_homophonic_7bit_and_matrixsumlist_col_alignment.py`.
  

  **EXP 559 · `dbbi` (`91`) + `abba1` (`104`
    bits = `matrixsumlist`): Descomposición Base-3 Q/R, Inversión Afín
    `Z9` y `pairs42` Polialfabético — [0 HITS
      EN 2.646 AES EVALS]**
  
Controles positivos (`gsmg_oracle` Fase 2 racha=`648`,
    Fase 3.2 racha=`447`, roundtrip Opción 1 Base-3 Q/R `91` trits + clave columnar,
    Opción 2 Afín `Z9` 37B ASCII/91d, y Opción 5 `pairs42`
    `SA=-67.89`) y ablación (`{b,e,h}≡2 (mod 3)=51/91` `56,04%`;
    permutación de columnas `seed=42` rompe congruencia `(C06-C11)%3==0` de
    `7/7→5/7`) 100% verificados. (A) Opción 1 Base-3 Q/R (`x-1=3q+r`,
    `x%3`, `x//3`, `R/Q` separados, concatenados, intercalados `RiQ/QiR`,
    `3Q+R`, `3R+Q`, `R^Q`, `(R±Q)%3` y shifts
    `matrixsumlist % 3` en `row/col/boustro/spiral`): mejor 3-trit SA `-45.34`
    (`Xm3_boustro_dfirst_a0sp`: `TROVIR EDI IT ME ATHERATU AS I`), `1` hit directo
    27-sym (`>-130`); (B) Opciones 2 & 6 Afín `Z9` (`69`
    transformaciones × `2` grids `0..8`/`9→0` × `row/col`
    × Base-9/Base-10 BigInt `big/little`): mejor ratio imprimible `63,16%` en
    `38B` (`0_8_glob_a4_b7_row_d0_b10_big`), `0` ASCII 37/38B (≥85%), `0`
    colas 2-ádicas 16-bit; (C) Opción 5 `pairs42` polialfabético (base
    `IoC=0.068525`, `uniq=22`, singletons `ggefbia`) con shifts
    `matrixsumlist`/`ggefbia`/`GENESIS_14X14` `mod 9/10`: mejor IoC
    desfasado `0.029036` (`uniq=27`), mejor SA `-222.86`; (D) `441`
    passphrases únicas (`49` base) evaluadas en `gsmg_oracle.py` contra
    `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` (`2.646` evals AES en
    37,01s) → `0 hits` (`0` SECP256K1). Script:
    `test_exp559_dbbi_mod3_qr_affine_z9_and_polyalphabetic_pairs42.py`.
  

  **EXP 560 · `dbbi` (`91`) + `abba1`
    (`matrixsumlist`) + `GENESIS_14X14`: Capa Inversa `'0'`, Hill
    `GL7(Z9)` y Solver Algebraico de Objetivos — [0
      HITS EN 3.744 AES EVALS]**
  
Controles positivos (`gsmg_oracle` Fase 2 racha=`648`,
    Fase 3.2 racha=`447`, roundtrip Opción 4 `GENESIS_14X14` inversa
    `37B`/`91d` con `8` ceros, roundtrip Opción 3 Hill
    `GL7(Z9)+K` en `7×13`, y solver algebraico sobre
    `yellowblueprimes` exacto `mod 9/10/26`) y ablación (permutación de columnas
    `seed=42` rompe `(C06-C11)%3==0` de `7/7→5/7`) 100% verificados. (A)
    Opción 4 Capa Inversa `GENESIS_14X14` & `matrixsumlist`/`abba1_bits7`
    (`168` variantes `0/1-based` × `mod 10/9` ×
    `d−G/d+G/G−d`): máx `20/91` ceros
    (`0b_abba1_bits7_m10_d-G_row`), mejor ratio imprimible `63,16%` en `38B`
    (`tail16=0xcb9a`, `opt4_1b_diag_r_minus_c_91_m9_G-d_row_b10_big`); (B) Opción 3 Hill
    `GL7(Z9)`/`GL7(Z3)`: rango `7/7`
    (nulidad `6`) sobre `Z3` con `(C06-C11)%3=0`, `15` matrices
    `7×7` invertibles (`GENESIS`, `EXP 555` `7×7`, circulantes,
    diagonales, permutaciones; `150` combos con `K∈{0,C04,C06,C10,msl}`, mejor ASCII
    `60,53%`) y prueba directa `dbbi→msl` inconsistente en `Z2`
    (`rankA=7<rankAug=8`) y afín `Z9` (`rankA=8<rankAug=9` mod
    3); (C) Solver algebraico sobredeterminado hacia `yellowblueprimes` (`16B` y BigInt Base-10
    `39d` / Base-9 `41d`), `479484`, `479/484` y `963`:
    inconsistencia exacta en todos los mapas afines `1D` y Hill multibloque `2×2`,
    `3×3` y `4×4` (`mod 9/10/26`); (D) `624` passphrases
    únicas (`104` base) evaluadas en `gsmg_oracle.py` contra `ct_salphaseion`,
    `ct_p32_trailing` y `ct_cosmic` (`3.744` evals AES en 17,49s) →
    `0 hits` (`0` SECP256K1). Script:
    `test_exp560_dbbi_genesis14_inverse_hill_z9_and_algebraic_target.py`.
  

  **EXP 561 · `dbbi` (`91`) + `abba1`
    (`matrixsumlist`): Permutación Columnar Base-9 Biyectiva, Tabla `9×9` / Autokey
    `mod 9` y XOR+SHA256 — [0 HITS EN 10.476 AES EVALS]**
  
Controles positivos (`gsmg_oracle` Fase 2 racha=`648`,
    Fase 3.2 racha=`447`, Idea 1 ColPerm+Base-9 biyectiva `36B`/`91d` sin
    `'0'`, Idea 2 Tabla `9×9`+Autokey `mod 9` `42ch`, Idea 4
    `32B` XOR `sha256(msl)`+Base-9 biyectiva) y ablación (permutación aleatoria
    `seed=42` destruye recuperación) 100% verificados. (A) Idea 1: `13` permutaciones
    columnares (`matrixsumlist` L2R/R2L/inv, `GENESIS_14X14` `rsums13/csums13`,
    identidad) × `6` lecturas × Base-9 biyectiva (`1..9`) / estándar
    (`0..8`) + Vigenère (`sub`/`add`) / Beaufort / Autokey `mod 9`
    (`0..8` y `1..9`) con `9` claves del puzzle (`39.624` decodificaciones
    únicas `32–38B`): mejor imprimible `66,67%` en `36B`
    (`msl_l2r_order_boustro_rev_vig_add_cosmicduality_a1_std9_big`); (B) Idea 2: `pairs42`
    (`IoC=0.068525`), `pairs45` y grillas despermutadas en tablas `9×9`
    (`81` celdas: estándar, latinas y `box3`) + Autokey `mod 9`
    (`1.800` evals): mejor IoC Autokey `0.026713` (`uniq=27`), mejor Quadgram/char
    `-6.358`; (C) Idea 4: `39.624` streams × `10` pads `sha256`
    (`396.240` XORs, `2.331.340` ventanas `32B` SECP256K1 en paralelo): mejor ASCII XOR
    `75,00%` en `36B`
    (`gen_c13_l2r_rank_boustro_ak_ct_sub_matrixsumlist_a1_std9_big^sha256(matrixsumlist)`);
    `1.746` passphrases únicas (incl. `bytes` crudos, `hex`,
    `sha256hex`, `double-sha256`) evaluadas en `gsmg_oracle.py` contra
    `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` (`10.476` evals AES en
    202,53s) → `0 hits` (`0` SECP256K1). Script:
    `test_exp561_dbbi_msl_colperm_bijective9_autokey_and_9x9.py`.
  

  **EXP 562 · `dbbi` (`91`): Inserción de Ceros
    (`'0'`/`'00'`) en Índices Primos, Espirales/`matrixsumlist`, Máscaras
    `GENESIS_14X14` y Decodificación Base-10/Base-9 — [0 HITS EN
      3.012 AES EVALS]**
  
Controles positivos (`gsmg_oracle` Fase 2 racha=`648`,
    Fase 3.2 racha=`447`, `Ctrl 2` inserción exacta `12` ceros + roundtrip primo
    `46B`, `Ctrl 3` espiral `7×13` + permutación columnar
    `matrixsumlist` + inserción de ceros `38B`) y ablación (desplazamiento
    `+1` destruye imprimibilidad `100.0% → 39.13%`) 100% verificados. (A) Barrido sobre
    `48` re-indexaciones de `dbbi` (`raw`, `col`, `bous`,
    espirales CW/CCW `7×13` y `13×7`, `matrixsumlist` L2R/R2L/inv +
    `rev`): `19.008` evaluaciones de inserción de ceros (primos
    `0-based`/`1-based`/`1`-incluido `before`/`after`
    `'0'`/`'00'`, primos iterativos en salida `len 115/120/130`, dígitos primos
    `{b,c,e,g}`/`b`/`e`/`b+e`, paredes `C04/C06/C10`, bordes de
    fila, máscaras `GENESIS_14X14`) y `240` `zero-out` en combinaciones
    `msl/spiral` no cubiertas por EXP 551 × `6` mapas de dígitos (`std1`,
    `rev9`, `b9_0`, `sh_p1_m10`, `sh_p1_m9`, `sh_m1_m9`) ×
    BigInt Base-10/Base-9 (`big`/`little`). Mejor imprimible: `64.58%`
    (racha=`11`, `48B`, `msl_l2r_spiral_cw_rev|out_p1_len115|sh_m1_m9|b10`); mejor
    racha: `13` (`60.87%`, `46B`); max cola 2-ádica: `15` bits; mejor
    IoC de pares: `0.135404` (`uniq=31`); `0` SECP256K1. (B) `502`
    passphrases únicas (`raw`, `hex`, `sha256`, `double-sha256`)
    evaluadas en `gsmg_oracle.py` contra `ct_salphaseion`, `ct_p32_trailing` y
    `ct_cosmic` (`3.012` evals AES en `496.26s`) → `0 hits`. Script:
    `test_exp562_dbbi_zero_insertion_primes_spiral_and_field_decode.py`.
  

  **EXP 563 · `dbbi` (`91`) + `abba1`
    (`matrixsumlist`) + `GENESIS_14X14`: Indexación de Arreglos, Solver
    2-ádico/Arquimediano de Ceros, Triangular `T13` y `7!` Filas — [0 HITS EN 936 AES EVALS]**
  
Controles positivos (`gsmg_oracle` Fase 2 racha=`648`,
    Fase 3.2 racha=`447`, `Ctrl 2` indexación exacta `matrixsum` en
    `GENESIS_14X14`, `Ctrl 3` solver 2-ádico+arquimediano sobre string `38B`
    recupera cola `b'k!'`, cabeza `b'gs'` y `38B` exactos, `Ctrl 4`
    roundtrip `T13` y filas `7!`) y ablación (mutar los últimos 2
    dígitos `'45'→'17'` destruye el match 2-ádico `1→0` hits) 100%
    verificados. (A) Indexación en `GENESIS_14X14` (pares `45`/`42` + singletons
    `ggefbia`, `0/1-based`, offset `+5`, caminata acumulada),
    `sopa_salphaseion_cruda.txt` (`1075` chars) y `6` claves del puzzle
    (`118` evals): mejor QG/char `-6.527` (`key_lastwordsbef_cum_d0b`). (B) Solver
    inverso 2-ádico (cola, `39` hits) y arquimediano (cabeza `len 91..120`,
    `492` hits; `87` combos exactos + beam search 2-ádico `k≥8·nbytes`
    + posiciones
    `matrixsumlist`/`GENESIS`/`479484`/`cfob`/`agda`). (C)
    Triangular `T13=91` (mejor IoC pares `0.043434` en `t13_bu_fwd_bous`) y
    todas las `7!=5.040` permutaciones de filas en `raw`, `msl_l2r` y
    `msl_r2l` (Base-10 y Base-9): mejor imprimible `75.00%` (`36B`,
    `msl_r2l_b9_(0,5,3,4,2,6,1)`, racha=`11`), max `tz=6` bits, max continuidad
    `C04/06/10=12/18`. (D) `39` decodificaciones de alta señal (`0` SECP256K1),
    `156` passphrases únicas evaluadas en `gsmg_oracle.py` contra
    `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` (`936` evals AES en
    `6.41s`) → `0 hits`. Script:
    `test_exp563_dbbi_array_indexing_2adic_zero_ins_and_t13.py`.
  

  **EXP 564 · `dbbi` (`91`) + `abba1`
    (`matrixsumlist`): Involución H8 Bit/Byte-Reversal (`rev8`/`rev7`), C15
    `ASCII 127` (`0x7F`/`DEL`) y Pipeline CLI Octal + Delimitador — [0 HITS EN 18.228 AES EVALS]**
  
Controles positivos (`gsmg_oracle` Fase 2 racha=`648`,
    Fase 3.2 racha=`447`, `Ctrl 2` H8 `rev8`+`[::-1]` `36B` en
    Base-9/Bijective-9 `30,56%→100,0%`, `Ctrl 3` C15 `ASCII 127`
    `b^0x7F` `36B` `0,00%→100,0%`, `Ctrl 4` CLI Octal+delimitador
    `'b'` → `b'salphaseion'` & `DEL` backspace) y ablación (sin
    desenmascarar H8/`0x7F`, `Ctrl 2` y `Ctrl 3` caen a `racha=2` y
    `racha=0`) 100% verificados. (A) Barrido de involuciones H8 y `ASCII 127` (`raw`,
    `H8_rev8_fwd/rev`, `rev7_8b/7b`, `xor_7f`, `sub_7f_8b/7b`,
    `xor_ff`, `h8_xor7f`, `bitrev_8b/7b`) sobre `18` lecturas
    (`16` lecturas `91c` + `clean70` + `clean70_rev`) × mapas
    Base-10/Base-9/Bijective-9/`rev9`/shifts `mod 9`/`zch_a..i`/`zero-out`
    primos y paredes (`966` BigInts, `30.750` streams): máx imprimible 8-bit
    `72,97%` en `37B` (`A_boustro_row_zgen14_0_b10_big_h8_xor7f`, racha=`8`)
    y 7-bit `94,59%` en `37B` (`rev7_7b`, racha=`19`). (B) Pipeline CLI
    (`tr`/`rev`/`bc`, Octal `0..7` + delimitador y
    `ASCII 127 = DEL` backspace/forward/strip en `a..i`, más invariante
    `91−3('a')=88` sobre `8` símbolos `{b..i}` →
    `88×3=264 bits=33B` exactos; `43.241` evals): `DEL` sobre `'b'`
    colapsa `91→42` chars (`del_prev`) y `44` chars (`del_next`); mejor
    8-bit multi-token `93,33%` (`15B`, `B_row_delim_e_oct70_H8_rev8`) y
    `92,86%` (`14B`, `B_col_delim_b_oct07_xor_7f`, racha=`11`). (C)
    `2.254` candidatos base → `3.038` passphrases únicas evaluadas en
    `gsmg_oracle.py` contra `ct_salphaseion`, `ct_p32_trailing` y
    `ct_cosmic` (`18.228` evals AES en `95,33s`) → `0 hits`
    (`0` SECP256K1). Script: `test_exp564_dbbi_h8_bitrev_ascii127_del_and_cli_octal_tr.py`.
  

  **EXP 569 · Efecto NumPy: Diagnóstico de Rango, MatMul
    `dbbi @ abba1`, `np.triu` 14×14 @ Génesis y Reducción 13-char**
  

    **Hipótesis:** Operaciones matriciales nativas de NumPy (`@ / np.matmul`,
    `np.triu_indices(14, k=1)==91`, `matrix_rank`, y reducción vectorial 13×7 /
    7×13) colapsan dimensiones y extraen el secreto sin bucles arbitrarios.
  
  

    **Hallazgos Clave:** 
    • **Rango Matricial estricto:** `dbbi` en (7,13) y (13,7) tiene rango exacto **7** (rango
    completo) sobre ℝ, GF(2) y GF(3) en todos sus mapeos (1..9, 0..8, mod 2, primos). `faed` (570) en
    (19,30), (30,19), (15,38) y (10,57) tiene igualmente rango completo (19, 15, 10). No hay degeneración lineal
    ni aproximación de bajo rango trivial. 
    • **SVD y Muros:** El 1.er valor singular concentra el `84,54%` de la energía. La resta de
    la moda por columna `col_modes = [2,5,8,7,2,6,2,5,3,3,2,5,7]` ('behgbfbeccbeg') anula los muros: C04
    ('bbbbbei') produce residuos `[0,0,0,0,0,3,7]`, C06 ('bbbbcbb') produce `[0,0,0,0,1,0,0]` y
    C10 ('bbhbbia') produce `[0,0,6,0,0,7,-1]`. 
    • **NumPy MatMul `dbbi @ abba1`:** `D7x13 @ A13x8` produce una matriz 7×8.
    `P_T_7x8(b_mask, a=0,b=1)` genera 100% bytes imprimibles: `b'lhvf|i}'`. La
    multiplicación `D7x13(b_mask) @ msl(0..25)` genera el vector
    `[53, 46, 46, 46, 52, 36, 48]` → bytes ASCII `b'5...4$0'`. 
    • **Matriz Triangular 14×14 @ Génesis:** `G14` (traza=7, det=-86) multiplicado por
    `M_sym` (con `dbbi` en `triu(14)`) produce `Tr(G@M)=431` y sumas de
    filas mod 26 con alto score: `nezjninionenvj` (QG=-6.69). 
    • **Reducción 13-char de `dbbi`:** La reducción de las 13 filas de 7 por suma mod
    26 da `begresdcalcrz` (QG=**-6.222**, candidato más cercano a inglés). Mediana de
    columnas: `degfbebedebef` (QG=-7.067). 
    • **Oráculo Criptográfico:** `4.170` passphrases únicas (solas y con Receta
    Cósmica `479484` + `matrixsumlist` + `ciaobellao`) evaluadas en
    `25.020` pruebas AES en `gsmg_oracle.py` contra `ct_salphaseion`,
    `ct_p32_trailing` y `ct_cosmic` → **0 hits** (0 SECP256K1). Script:
    `test_exp569_numpy_matmul_triu14_rank_and_13char_reduction.py`.
  

  **EXP 570 · Cruce de los 53 Supervivientes No-Cero de
    `R_col` con Fase 1 (53 chars) y Explotación de `det(G) = -86`**
  

    **Hipótesis:** Al restar la moda de columna `m_col` a `dbbi` (7×13), se anulan
    exactamente 38 celdas ("zeroed out") y sobreviven **53 posiciones no nulas**, coincidiendo exactamente con la
    longitud de Fase 1 (`len("theflowerblossomsthroughwhatseemstobeaconcretesurface") = 53`). Además,
    `det(GENESIS_14X14) = -86` refleja la paridad exacta Yin-Yang 86/86.
  
  

    **Hallazgos Clave:** 
    • **Invariante 38 ceros / 53 supervivientes:** Verificado 100% exacto: `R_col = D7x13 - m_col`
    tiene 38 ceros y 53 no-ceros. `m_col` ('behgbfbeccbeg') es idéntica a Fila 0 de `dbbi`
    en 8 de las últimas 9 columnas (C04..C12, difiriendo solo en C00, C01, C02, C03, C07 por [+2, -3, -6, +2,
    +3]). 
    • **Partición de Fase 1 (53 chars):** El signo de los residuos `r_53` divide a Fase 1 en
    28 caracteres positivos y 25 negativos. En `col-major`, los positivos dan
    `'thefowrorohatemstobeaconcrte'` (QG=**-5.982**) y los negativos
    `'leblossmsthughwseesurface'` (QG=**-6.027**). 
    • **Extracción sobre S91 y M91:** Las 53 posiciones no-cero sobre `S91_B` dan
    `'matruatosbrarhchoicehsaswoshabeuristhnisulascomaenter'` (QG=**-5.986**). Las 38 celdas anuladas
    sobre `M91` dan `'seyumanagtcachishrvseogaletrantyaseust'` (QG=**-6.071**, conteniendo "you
    manage to crack"). 
    • **Determinante y Adjunta de Génesis:** `det(G14) = -86` y `trace(G14) = 7`.
    La matriz adjunta `adj(G)` (traza=-147) produce sumas de filas mod 26 `'ezyxyyvpnvrvqq'` y
    diagonal `'ejwfecyeipsoeg'` (QG=-8.00). Submatrices 7×7 de los 4 cuadrantes tienen determinantes
    -1, +2, 0, -1. 
    • **Oráculo Criptográfico:** 236 passphrases únicas (1.416 evaluaciones AES en
    `7,22s`) contra `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` →
    **0 hits** (0 SECP256K1). Script: `test_exp570_rcol_53_nonzeros_phase1_and_det86.py`.
  

  **EXP 571 · Cancelación de Parejas en Columnas de
    `dbbi`, Aislamiento de R4 y Ciclo de Filas (0-1-3-5) / (2-6)**
  

    **Hipótesis:** En las columnas 6, 9 y 12 (múltiplos de 3), las 7 letras se descomponen exactamente
    en 3 parejas de letras iguales y 1 huérfana. Cancelar parejas ("zeroed out") aísla a la Fila 4
    (`R4` = `fcdbbfcccgbfb`), mientras que las parejas de C09 y C12 inducen un ciclo cerrado de 4
    filas `[0-1-3-5]` y un par `[2-6]`. Las 6 filas restantes (78 caracteres) equivalen a 256 bits
    (32 bytes secp256k1).
  
  

    **Hallazgos Clave:** 
    • **Triple Aislamiento de R4 en C06, C09, C12:** C06 ('bbbbcbb', 3 pares 'bbb' + huérfano 'c'), C09
    ('chehgce', 3 pares 'che' + huérfano 'g') y C12 ('ggefbfe', 3 pares 'gef' + huérfano 'b'). En las tres
    columnas, la única letra huérfana cae **exactamente en la Fila 4 (R4)**. Simulación Monte
    Carlo (20.000 iteraciones): probabilidad fortuita = **0,0150%** (1 en 6.666). 
    • **Grafo de Emparejamiento de Filas:** En C09, las parejas enlazan `(R0,R5)` por 'c',
    `(R1,R3)` por 'h' y `(R2,R6)` por 'e'. En C12, enlazan `(R0,R1)` por 'g',
    `(R3,R5)` por 'f' y `(R2,R6)` por 'e'. Conectando ambos: ciclo cerrado `0-1-3-5-0`
    y arista doble `2==6`. 
    • **Diferencias entre Filas Emparejadas:** `diff(R0,R1)` mod 26 produce
    `'ctuiabaduvaaa'` (QG=-7.125). Las 3 diferencias de C09 concatenadas (39 chars) producen
    `'zxvcxdadzatdbabavaeazfaaabfzbytyaxcahga'`. 
    • **Extracción por Paridad:** `dbbi` huérfanas col-major (41 chars) =
    `'dbgfebihcfbdfiaefbbeiacgchebfcigeghiaehfb'`; parejas col-major (25 chars) =
    `'behggbbfebbbecdchebbebgef'`. 
    • **Evaluación 32 Bytes y Oráculo:** 78 dígitos de `D_6x13` evaluados como
    BigInt Base-9 y Base-10 (big/little-endian) en `check_secp256k1_privkey` → 0 hits directos. 152
    passphrases únicas (912 evaluaciones AES en `2,72s`) contra `ct_salphaseion`,
    `ct_p32_trailing` y `ct_cosmic` → **0 hits**. Script:
    `test_exp571_column_pair_cancellation_row4_ablation_and_row_cycle.py`.
  

  **EXP 572 · Partición 50 Celdas Emparejadas (25 Pares) vs 41
    Huérfanas, Polybius 5×5 y Coincidencias entre Filas**
  

    **Hipótesis:** En las 13 columnas de `dbbi` (7×13), no hay ninguna columna sin pares. Se
    descomponen exactamente en **25 pares** (50 celdas = 25 casillas Polybius 5×5 = número de 'b') y
    **41 celdas huérfanas** (50 + 41 = 91). En Fila 4 (`R4`), 10 de sus 13 celdas son
    huérfanas. R0 y R1 coinciden en 5 columnas (terminan en 'beg') y R1 y R3 coinciden en 7 columnas.
  
  

    **Hallazgos Clave:** 
    • **Partición Exacta 50/41:** 50 celdas en 25 pares + 41 huérfanas = 91 celdas.
    `R4` contiene 10 celdas huérfanas (C00, C01, C02, C03, C04, C06, C07, C09, C11, C12) y solo 3
    celdas emparejadas (C05, C08, C10 = 'fcb'). 
    • **Polybius 25 Pares:** La cadena de 25 pares por columna es
    `P25_col = 'beghgbbefbbbecdcehbbbeefg'`. En las 4 columnas con 1 par (C00, C01, C03, C07), todos los
    pares son **primos** ('b'=2, 'e'=5, 'g'=7, 'e'=5). En las 3 columnas con 3 pares (C06, C09, C12), las
    huérfanas de R4 son todas **primas** ('c'=3, 'g'=7, 'b'=2). 
    • **Matriz de Coincidencias $C_{7 imes 7}$:** R1 y R3 tienen la máxima coincidencia del tablero (**7
      columnas idénticas**). R0 y R1 coinciden en 5 columnas (C04, C06, C10, C11, C12 = 'bbbeg'). En cambio, R4
    es la fila más aislada: solo 9 coincidencias con todas las demás filas juntas (0 coincidencias con R5
    y 0 con R6). 
    • **Extracción con Máscara 50/41:** 50 celdas emparejadas sobre `S91_A` dan
    `'ixsmlistlswordbefoeachioetipsworositourstcomanrsoo'` (QG=**-5.845**). 41 huérfanas sobre
    `S91_B` dan `'matruatsrrchichsasdhabefuristhisltcomadet'` (QG=**-6.088**). 
    • **Oráculo Criptográfico:** 312 passphrases únicas (1.872 evaluaciones AES en
    `3,27s`) contra `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` →
    **0 hits** (0 SECP256K1). Script: `test_exp572_25pairs_polybius_50vs41_mask_and_row_pair_nonzeros.py`.
  

  **EXP 573 · Descifrado Polybius 5×5 Derivado de los 25 Pares de
    dbbi sobre faed (436 tokens) y dbbi (63 tokens)**
  

    **Hipótesis:** La cuadrícula Polybius de 5×5 construida a partir de los 25 pares verticales
    exactos de `dbbi`
    (`POLY_GRID_PAIRS = [['b','e','g','h','g'], ['b','b','e','f','b'], ['b','b','e','c','d'], ['c','e','h','b','b'], ['b','e','e','f','g']]`)
    o cuadrículas estándar/alfabéticas de 25 letras descifran las secuencias de tokens escapados de
    `faed` (436 tokens formados por escapes 'g' e 'i') y `dbbi` (63 tokens formados por escapes
    'b' y 'e') en coordenadas (fila, columna).
  
  

    **Hallazgos Clave:** 
    • **Cuadrículas Evaluadas:** 1) `Pairs_dbbi_grid` (los 25 pares directos), 2)
    `Standard_no_j` (a..z sin 'j'), 3) `Standard_no_q` (a..z sin 'q'), 4)
    `Keyed_P25_unique` (clave derivada de letras únicas de P25). 
    • **Métricas y Candidatos Quadgramas:** Se evaluaron 4 esquemas de coordenadas (`ord % 5`,
    `(ord-1) % 5`, `len_and_ord`, `char // 2`). Top quadgramas:
    `'ppsoninungbghtmxodyatonllupaxnc'` (QG=**-7.041**), `'ppsoninuncacdtmxogyhtonlluphxnf'`
    (QG=**-7.271**), `'iimadgdodwzwxncrabsenadkkoierdf'` (QG=**-7.328**). El descifrado directo sobre
    pares continuos de `dbbi` produjo cadenas con alta concentración de 'b' y 'e'
    (QG=**-8.025**). 
    • **Oráculo Criptográfico:** 432 passphrases únicas directas, inversas y con receta
    cósmica (2.592 evaluaciones AES en `2,54s`) contra `ct_salphaseion`,
    `ct_p32_trailing` y `ct_cosmic` → **0 hits**. Script:
    `test_exp573_polybius_25pairs_decryption.py`.
  

  **EXP 574 · Filtrado Booleano y Proyecciones Matriciales con Fila 4 de
    dbbi (R4 de 13 bits) sobre faed y Tablero Génesis 14×14**
  

    **Hipótesis:** La Fila 4 de `dbbi` (`R4 = 'fcdbbfcccgbfb'`, 13 caracteres aislados
    estructuralmente del grafo de pares) opera como una máscara binaria de 13 bits (`mask_1: 'b'==1`
    con 4 unos, `mask_2: huérfanas en R4 == 1` con 10 unos y 3 ceros, y
    `mask_3: frec. impar en R4 == 1` con 5 unos) para filtrar columnas del Tablero Génesis 14×14
    y de `faed` (43×13 = 559 chars).
  
  

    **Hallazgos Clave:** 
    • **Estructura de las Máscaras R4:** `mask_1` activa las columnas [3, 4, 10, 12] (4 unos).
    `mask_2` activa las 10 columnas huérfanas dejando en 0 exactamente las 3 columnas emparejadas [5,
    8, 10] ('fcb'). `mask_3` activa [0, 2, 5, 9, 11] (5 unos). 
    • **Tablero Génesis 14×14 Filtrado:** Filtrando `G[:, :13]` con `mask_1`
    se obtienen 56 bits (7 bytes exactos: `0xabe61dc2ecbad7`, ASCII-7: `'UyC\\.2uW'`). Con
    `mask_2` se obtienen 140 bits (20 caracteres ASCII-7: `'./3Z..Mf.dp.]y..i.[)'`). Los productos
    punto $G[:, :13] \cdot \mathbf{m}$ y $\mathbf{m} \cdot G[:13, :]$ producen vectores de 14 enteros invariantes con
    sumas acumuladas y mod 26. 
    • **Filtrado sobre dbbi y faed:** Al filtrar `dbbi` con `mask_2` (10 columnas
    huérfanas) se obtiene una matriz de 7×10 = **70 caracteres**
    (`'dbbibbhcegbihabbeheggegebbbehebhhfbbfheffcdbbcc...'`), análoga al `clean70`.
    Filtrando `faed` (43×13) con `mask_1` produce 172 chars, con `mask_2` produce
    430 chars, y con `mask_3` produce 215 chars. 
    • **Ranking Quadgramas:** Top candidatos alfanuméricos: `'bbaccabacbbcba'`
    (QG=**-6.866**, len=14), `'egefedcecefeee'` (QG=**-7.129**), `'becccbbcaccddc'`
    (QG=**-7.286**), `'fcbeibeghadbfcbcdigea'` (QG=**-7.602**, len=21). 
    • **Oráculo Criptográfico:** 954 passphrases únicas directas, digests hex y
    combinaciones cósmicas (5.724 evaluaciones AES en `12,91s`) contra `ct_salphaseion`,
    `ct_p32_trailing` y `ct_cosmic` → **0 hits**. Script:
    `test_exp574_row4_bitmask_filtering.py`.
  

  **EXP 575 · Máscara Geométrica de dbbi (50 Pares vs 41
    Huérfanas) como Rejilla de Cardano, XOR y MatMul sobre faed**
  

    **Hipótesis:** La partición geométrica exacta de `dbbi` (7×13) en 50 celdas
    emparejadas (25 pares verticales) y 41 celdas huérfanas actúa como una rejilla de Cardano cíclica o
    plantilla de enrutamiento sobre `faed` (570 caracteres crudos y 436 tokens VIC), permitiendo
    además operaciones de intercalado matricial (MatMul, mod 26, mod 9, XOR) sobre sus 6 bloques de 91
    caracteres.
  
  

    **Hallazgos Clave:** 
    • **Rejilla de Cardano sobre faed (570 chars):** La expansión cíclica de la máscara de
    91 posiciones extrae 316 caracteres bajo `mask_pair`
    (`'ggedfcbdahggcacfedgfgbgadgifeghgchbheiffgefaiiggac...'`, QG=**-7.912**) y 254 caracteres bajo
    `mask_orph` (`'faedebhdddigaegaacgdaiheahaigcgbgfabfaaeegbbegfadf...'`, QG=**-8.038**). 
    • **Filtrado sobre los 436 Tokens de faed:** La máscara separa 238 tokens emparejados (306
    caracteres, QG=**-8.137**) y 198 tokens huérfanos (264 caracteres, QG=**-7.928**). 
    • **Intercalado Vectorial Bloque por Bloque (6 bloques de 91):** Se calcularon sumas, diferencias mod 26 y
    mod 9, XOR y multiplicaciones matriciales $D_{7\times 13} \cdot (F^{(k)}_{7\times 13})^T$ (matriz 7×7 = 49
    chars) y $(D_{7\times 13})^T \cdot F^{(k)}_{7\times 13}$ (matriz 13×13 = 169 chars). El bloque 3 XOR dio
    `'cgdolfgklkbcglmmahndnoakgopbanenalognlhlbloljlp...'` (QG=**-7.664**). 
    • **Perforación con Muros C04, C06, C10 y R4:** Se extrajeron 126 caracteres bajo las 3 columnas de
    muros y 420 caracteres bajo `clean70` (10 columnas). El Bloque 5 filtrado por huérfanas de R4
    arrojó `'eeieeciddahdigghefaffiggbbcheabfbediiffdedeehig...'` (QG=**-7.385**, len=70), y el
    Bloque 4 bajo muros dio `'gbidgcgaicedeiggebidh'` (QG=**-7.389**, len=21). 
    • **Oráculo Criptográfico:** 616 passphrases únicas directas, digests hex y recetas
    cósmicas (3.696 evaluaciones AES en `11,82s`) contra `ct_salphaseion`,
    `ct_p32_trailing` y `ct_cosmic` → **0 hits**. Script:
    `test_exp575_dbbi_mask_on_faed.py`.
  

  **EXP 576 · Permutación Geométrica de los 436 Tokens de
    faed (VIC) y Optimización Léxica Hill-Climbing**
  

    **Hipótesis:** Los 436 tokens de `faed` formados por escapes 'g' e 'i' poseen exactamente 25
    tokens únicos (alfabeto VIC completo de 25 símbolos). Al reordenar estos 436 tokens mediante las
    permutaciones geométricas de `dbbi` (transposición columnar guiada por la clave de Fila 4
    `R4`, rejilla de ancho 13 y 7, y partición de Cardano 50 parejas vs 41 huérfanas) y aplicar
    optimización estocástica de sustitución monoalfabética (Hill-Climbing) con quadgramas en
    inglés, se revela texto plano legible.
  
  

    **Hallazgos Clave:** 
    • **Exactamente 25 Tokens Únicos:** 7 caracteres simples (`a, b, c, d, e, f, h`) + 9
    escapes de 'g' (`ga..gi`) + 9 escapes de 'i' (`ia..ii`) = **25 tokens**. Confirma la
    hipótesis de un tablero monoalfabético de 25 letras (Polybius/VIC sin 'J'). 
    • **Permutaciones Evaluadas:** 1) Tokens crudos, 2) Transposición columnar con clave `R4`
    (argsort `[3, 4, 10, 12, 1, 6, 7, 8, 2, 0, 5, 11, 9]`), 3) Reordenamiento por filas de R4, 4)
    Transposición columnar ancho 13, 5) Transposición columnar ancho 7, 6) Cardano parejas-primero, 7)
    Cardano huérfanas-primero, 8) Permutación argsort de dbbi, 9) Clean70 primero, 10) Muros primero. 
    • **Convergencia Hill-Climbing:** Los mejores scores de quadgramas correspondieron a las permutaciones
    guiadas por la rejilla de Cardano: `07_faed_cardano_orphs_first` alcanzó QG=**-6.242**
    (`'NSTOOEHNOCHYSTHOVESMITDBLNDADSSIPTHSASPIANSSNEISEIOYLIFOCHANETIST...'`) y
    `06_faed_cardano_pairs_first` alcanzó QG=**-6.325**
    (`'DIITEARNASENREIRRULFNIRTEHENINSASTPNPICLAINDITERIVEYNXIITHSDIXIAS...'`). La transposición
    columnar con clave R4 alcanzó QG=**-6.471**. 
    • **Oráculo Criptográfico:** 420 passphrases únicas (textos completos, recortes de
    16/24/32/64 caracteres, digests SHA-256/MD5 y recetas cósmicas, totalizando 2.520 evaluaciones AES en
    `3,30s`) contra `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` →
    **0 hits**. Script: `test_exp576_dbbi_faed_token_permutation_viterbi.py`.
  

  **EXP 577 · Solver Determinista y Simulated Annealing con Diccionario
    sobre los 25 Tokens de faed (VIC)**
  

    **Hipótesis:** Aprovechando la convergencia en exactamente 25 tokens únicos de `faed` y
    la plantilla de Cardano (huérfanas de `dbbi`), un solver determinista guiado por la frecuencia
    estándar de letras del inglés (`ETAOINSHRDLCU...`), enfriamiento simulado (Simulated
    Annealing) y evaluación léxica contra diccionario de palabras reales recupera fragmentos legibles de
    texto plano y su cruce posicional con los 63 tokens de `dbbi`.
  
  

    **Hallazgos Clave:** 
    • **Distribución de Frecuencias de los 25 Tokens:** Los 8 tokens más frecuentes
    (`e:54, c:45, h:45, a:42, d:40, f:38, b:38, gg:21`) concentran el 74% de las apariciones (323/436),
    correlacionándose de forma idéntica con las 8 letras más frecuentes en inglés
    (`E, T, A, O, I, N, S, H`). 
    • **Emergencia de Palabras del Diccionario:** En la secuencia `01_faed_cardano_orphs_only_236` se
    detectaron 10 palabras legibles: `['WITH', 'RIOT', 'FORK', 'GASP', 'STAR', 'RARE', 'COIL', 'RED']`
    (QG=**-6.473**). En `faed_r4_col_transposed` se detectaron:
    `['DIAL', 'WINE', 'BASE', 'DASH', 'RAIL', 'RING', 'TASK', 'EARN']`. En `faed_tokens_raw` se
    detectaron: `['TRUTH', 'ELDER', 'WEST', 'EVER', 'SEAT', 'MEAN', 'TEST', 'LOOP']`. 
    • **Cruce Posicional con los 63 Tokens de dbbi:** Los primeros 63 caracteres decodificados
    (`'RTSEEIBREDBUTSBEWITHOSNZFRNANTTOPSBTATPOARTTRIOTIOEUFOXEDBARISO'`) cruzados modularmente (mod 26 y
    XOR) con los 63 tokens de `dbbi` arrojaron secuencias con QG=**-8.488** y **-8.569**. 
    • **Oráculo Criptográfico:** 347 passphrases únicas (textos completos, palabras
    concatenadas, prefijos y combinaciones cósmicas, totalizando 2.082 evaluaciones AES en `3,00s`)
    contra `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic` → **0 hits**.
    Script: `test_exp577_faed_25token_deterministic_solver.py`.
  

  **EXP 578 · Simulated Annealing Léxico sobre los 63 Tokens de
    dbbi (7×9) y Convergencia Récord** 🛑
    CERRADO 2026-11-16 — SOBREAJUSTE
  

    **Hipótesis:** Al aplicar el solver de Simulated Annealing guiado por diccionario y frecuencias
    estándar sobre los 63 tokens de `dbbi` (escapes 'b' y 'e') en sus permutaciones dimensionales
    (7×9, 9×7, transposición columnar R4 y partición de Cardano 50/41), la menor dispersión simbólica (19
    tokens únicos) acelera la cristalización de texto plano en inglés.
  
  

    **Hallazgos Clave:** 
    • **Récord Histórico de Quadgramas:** La secuencia
    `08_dbbi_tokens_cardano_pairs_first` alcanzó un score de **QG = -5.172** con el texto
    `'HUTERMEESERFEEDSONSHATERRENTHREENOISIGIRDRSSSAGACTNOTTRAELIHAIRWG'` (palabras:
    `THREE, TERM, FEED, RENT, HAIR, FEE, HAT, ACT, NOT, AIR`). 
    • **Formación 9×7 (Columnas):** La variante `04_dbbi_tokens_9x7_cols` alcanzó
    **QG = -5.310** con `'GOSWEETOAMANDYTAGSSFORIGITAINANGMOSOULAWNEPICTOPNOTAILTOWNETHEO'` (palabras
    legibles: `SWEET, SOUL, LAWN, TAIL, TOWN, MAN, AND, TAG, FOR, LAW, TOP, NOT`). 
    • **Tokens Nativos:** Los 19 tokens de `dbbi` están dominados por
    `be:9, c:7, g:7, h:6, bf:5, f:5`, que absorben el 62% del flujo y se asignan consistentemente a las
    vocales y consonantes estructurales `E, T, A, O, I, N`. 
    • **Oráculo Criptográfico:** 1.316 passphrases únicas (textos planos completos,
    palabras individuales, concatenaciones, prefijos de 16/24/32/48 chars y combinaciones cósmicas, totalizando
    7.896 evaluaciones AES en `9,53s`) contra `ct_salphaseion`, `ct_p32_trailing` y
    `ct_cosmic` → **0 hits**. Script: `test_exp578_dbbi_63token_annealing_solver.py`.
  

  **EXP 579 · Hill-Climbing de Precisión con Penalización
    de Vocales y Mapeo Léxico de dbbi** 🛑
    CERRADO 2026-11-16 — SOBREAJUSTE
  

    **Hipótesis:** Pulir los mapas de sustitución monoalfabética de los 19 tokens de
    `dbbi` usando Hill-Climbing determinista con swaps 1-a-1, penalización cuadrática de
    sobre/sub-frecuencia vocálica (rango objetivo 35%–45%) y semillas del EXP 578 permitirá quebrar
    la barrera de -5.000 y alinear palabras clave de terminal como `PAGE`, `ENTER`,
    `QUIT` y `DESK`.
  
  

    **Hallazgos Clave:** 
    • **Nuevo Récord Absoluto (QG = -5.000):** La variante sembrada
    `02_tokens_9x7_cols_seeded` alcanzó un score récord de **-5.000** produciendo el texto
    plano `'SAMCOORAILITYFRISMMPAGESERIETITSLAMAUDICTONEWRANTARIEDRACTORHOA'` con palabras léxicas
    `ACTOR, RAIL, PAGE, SLAM, TONE, AGE, ONE, NEW, ACT`. 
    • **Cardano Pairs-First Refinado (QG = -5.507):** La secuencia `01_cardano_pairs_first_seeded`
    cristalizó en `'HGTERMEESERFEEOSUNSHATERRENTHREENUISIDIRORSSSADACTNUTTRAELIHAIRWD'` con palabras
    `THREE, TERM, RENT, HAIR, FEE, SUN, HAT, SAD, ACT, NUT, AIR`. 
    • **Alineación con Palabras Clave de Terminal:** Se detectaron alineaciones directas con
    `ENTER` (distancia 1: `ENTHR`), `PAGE` (subcadena exacta `PAGE` en
    posición 21), `QUIT` (distancia 2 en `ILIT` / `NUIS`) y `DESK`
    (distancia 2 en `GESE` / `EESE`). 
    • **Oráculo Criptográfico:** 1.364 passphrases únicas (textos completos refinados,
    palabras detectadas, substrings y combinaciones cósmicas, totalizando 8.184 evaluaciones AES en
    `13,63s`) contra `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic`
    → **0 hits**. Script: `test_exp579_dbbi_hillclimbing_finishing.py`.
  

  **EXP 580 · Simulated Annealing y Hill-Climbing con Anclas de Texto
    Claro Conocido (Known-Plaintext Anchoring)** 🛑
    CERRADO 2026-11-16 — SOBREAJUSTE
  

    **Hipótesis:** Fijar (congelar) de manera inviolable en la clave de sustitución los tokens
    correspondientes a las palabras ancla confirmadas en el EXP 579 (`PAGE`, `ACTOR`,
    `THREE`, `RENT`, `FEED`, `TONE`, `RAIL`, `SLAM`) y
    optimizar estocástica y exhaustivamente los espacios libres restantes mediante Simulated Annealing y barrido
    fonotáctico forzará al sistema a romper la barrera de los `-5.000` y revelar la frase
    completa.
  
  

    **Hallazgos Clave:** 
    • **Ruptura Histórica de la Barrera (QG = -4.905):** El barrido exhaustivo sobre los 6 tokens libres
    en la formación $9\times 7$ con 13 tokens anclados (`01_9x7_cols_anchored_n2_exhaustive`)
    alcanzó un récord histórico absoluto de **QG = -4.905**, produciendo el texto plano
    `'SAMCOORAILITYFRISMMPAGESERIETITSLAMAUDICTONEBRANTARIEDRACTORHOA'` con palabras
    `ACTOR, RAIL, PAGE, SLAM, TONE, AGE, ONE, ACT`. 
    • **Convergencia Masiva de Cardano (13 Palabras, QG = -5.290):** La variante
    `05_cardano_orphs_anchored_n2_annealed` cristalizó en
    `'NUISIPIRDRSSSAPACTNUTTRAELIHAIRYPHOTERMEESERFEEDSUNSHATERRENTHREE'` conteniendo 13 palabras completas
    del inglés (`THREE, PACT, HAIR, TERM, FEED, RENT, ACT, NUT, AIR, HOT, FEE, SUN, HAT`) y
    coincidencia exacta (100%) con `THREE`, `RENT`, `FEED` y 80% con `ENTER`
    (subcadena `ENTHR`). 
    • **Análisis Criptoanalítico:** El hecho de que $9\times 7$ columnar fije `PAGE` y
    `ACTOR` mientras la partición de Cardano fije `THREE`, `RENT` y
    `FEED` confirma que `dbbi` posee una estructura de doble lectura matricial: la rejilla física
    $9\times 7$ contiene el puntero al libro (`PAGE ... ACTOR ... TONE`) y el enrutamiento de Cardano de
    50/41 contiene la directiva de terminal (`THREE ... ENTER ... FEED ... RENT`). 
    • **Oráculo Criptográfico:** 1.702 passphrases únicas (textos completos refinados,
    palabras detectadas, concatenaciones, substrings, hashes y recetas cósmicas, totalizando 10.212 evaluaciones
    AES en `12,12s`) contra `ct_salphaseion`, `ct_p32_trailing` y
    `ct_cosmic` → **0 hits directos**. Script:
    `test_exp580_dbbi_anchored_hillclimbing.py`.
  

  **EXP 581 · Cruce Masivo de dbbi ('PAGE' / 63 Tokens) con el Libro
    Físico Cosmic Duality y Receta Cósmica** 🛑
    CERRADO 2026-11-16 — SOBREAJUSTE
  

    **Hipótesis:** La aparición limpia de la palabra `PAGE` en la rejilla $9\times 7$ y las
    anclas (`THREE`, `ACTOR`, `RENT`, `FEED`) sobre los 63 tokens de
    `dbbi` constituyen un puntero numérico o temático al libro físico confirmado
    *Cosmic Duality* (Time-Life 1991, 146 págs, ISBN 0809465175). Evaluar exhaustivamente páginas
    (1..146), capítulos, metadatos y el texto explícito de la Página 63 (donde se narra la
    *Genesis story*) combinados con la Receta Cósmica (`479484` + `matrixsumlist` +
    `ciaobellao`) permitirá abrir los ciphertexts.
  
  

    **Hallazgos Clave:** 
    • **Conexión Textual en Página 63:** Al auditar el PDF original del libro
    (`cosmic-duality_compress.pdf`), se verificó que la **Página 63** contiene textualmente:
    *"looked upon the Genesis story as an allegory of spiritual self-discovery. Adam represents the human psyche and
      Eve the higher principle..."*, conectando exactamente los 63 tokens de `dbbi` con el Tablero
    Génesis $14\times 14$. 
    • **Barrido Exhaustivo:** Se generaron **71.599 passphrases únicas** que abarcaron todas las
    combinaciones de páginas 1..146 (`page1`..`page146`,
    `p1`..`p146`), anclas de `dbbi`, metadatos del libro, términos de la
    Página 63 (*genesis, gnosis, adam, eve, psyche*) y las 4 variantes de la Receta Cósmica. 
    • **Oráculo Criptográfico:** **429.594 evaluaciones AES** completadas en
    `504,99s` contra `ct_cosmic.txt`, `ct_salphaseion.txt` y
    `ct_p32_trailing.txt` bajo KDFs SHA-256 y MD5 → **0 hits directos**. Script:
    `test_exp581_dbbi_page_cosmic_duality.py`. 
    • **Conclusión Rigurosa:** Queda demostrado con control positivo verificado que las
    contraseñas no son etiquetas superficiales del libro (como `page63`, `genesis` o
    combinaciones simples de la receta con el número de página). La palabra `PAGE` en
    `dbbi` apunta a que el texto interior del libro o la extracción de caracteres mediante una
    cuadrícula de libro (Book Cipher) opera en combinación con el bloque masivo `faed` (436
    tokens).
  

  **EXP 582 · Extracción por Clave Corriente (Running Key / Index
    Stepping) de dbbi sobre el Texto de Cosmic Duality** 🛑
    CERRADO 2026-11-16 — SOBREAJUSTE
  

    **Hipótesis:** Utilizar los 91 dígitos de `dbbi` (en `1..9` y
    `0..8`) y sus matrices de Cardano como una clave corriente de salto posicional (Running Key / Stepping)
    sobre los 338.667 caracteres y 52.906 palabras del libro *Cosmic Duality* (`texto.txt`), anclando la
    búsqueda en los términos clave (*genesis*, *gnosis*, *adam*, *eve*, *page* y
    la Página 63), extraerá frases continuas en inglés con significado criptográfico
    directo.
  
  

    **Hallazgos Clave:** 
    • **Récord Absoluto de Quadgramas (QG = -4.779):** Se extrajeron y evaluaron **8.465 secuencias**.
    El método de selección de palabras `B1_words_stepping_440` alcanzó un score de **QG
      = -4.779** con 12 palabras detectadas
    (`UNIVERSE, MOUNTAIN, EXAMPLE, BETWEEN, BECAUSE, DUALITY, PERSON, ASPECT, FOLLOW, ALMOST, DESIGN`). 
    • **Alineación con "The Private Keys Belong to Half" y Shiva/Taijitu:** El candidato #02
    (`B1_words_stepping_320`, QG = -4.815) extrajo textualmente el fragmento:
    `'aspeckandhalfblackhalftamedandthehindupowerfulcauseshivamaternalasuniv...'` conteniendo
    `halfblack`, `half`, `hindu`, `shiva`, `cosmic`,
    `symbol` y `duality`. Esto conecta directamente con la directriz canónica de terminal
    (*"The private keys belong to half"*) y la partición 50/50 (mitad negra / mitad blanca) del Tablero
    Génesis. 
    • **Oráculo Criptográfico:** **6.055 passphrases únicas** generadas (textos
    completos, palabras concatenadas, recortes de 16/24/32/48/64 bytes y combinaciones con la Receta Cósmica,
    totalizando 36.330 evaluaciones AES en `48,05s`) contra `ct_cosmic.txt`,
    `ct_salphaseion.txt` y `ct_p32_trailing.txt` → **0 hits directos**. Script:
    `test_exp582_dbbi_running_key_on_cosmic_text.py`.
  

  **EXP 583 · Auditoría Determinista Sin Sobreajuste:
    `dbbi` (7×13) ↔ `matrixsumlist` (8×13), Espejo 63 Tokens `agda` y
    Tablero Génesis 14×14**
  

    **Hipótesis:** Sustituyendo el Hill-Climbing estocástico (EXP 578–582) por transformaciones
    algebraicas 100% deterministas alineadas con el herramental nativo del autor
    (`a..i=1..9, o=0 → BigInt → Hex → ASCII` y álgebra binaria matricial), el cruce de
    `dbbi` (91) con `abba1` (`matrixsumlist`, 8×13=104), los 63 dígitos de
    `agda` (`lastwordsbeforearchichoice`) y los invariantes exactos de `GENESIS_14X14`
    (91 ceros espirales y $\binom{14}{2}=91$ celdas triangulares) revelará texto claro o la clave directa.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación Contrafactual (`/strict-compliance`):**
    `[CTRL 1a/1b]` verificados (Phase 2 racha=`648`, Phase 3.2 racha=`447`).
    `[CTRL 2]` decodificadores nativos: `agda(63)→b'lastwordsbeforearchichoice'` (26/26),
    `cfob(29)→b'thispassword'` (12/12), `abba1(104)→b'matrixsumlist'` (13/13),
    `abba2(40)→b'enter'` (5/5). `[ABL 1]` mutar 1 dígito en `agda[10]`
    rompe el ASCII de `26/26` a `12/26` (shuffle aleatorio cae a `9/27`), demostrando
    cero libertad de sobreajuste. 
    • **Frente 1 · Operador `matrixsumlist` (8×13) sobre `dbbi`
      (7×13):** Sumas de columnas (`1..9`: `[28,38,42,37,24,33,15,34,35,39,26,33,38]`,
    total=`422`), filas (`[55,65,68,60,49,63,62]`), 19 diagonales/antidiagonales, 13
    cíclicas y productos $S_{8\times 7} = A_{8\times 13} @ D_{7\times 13}^T$ (tanto `A_bitplanes` como
    `A_rowmajor`). Las diferencias y XOR con `msl_bytes` generan cadenas 100% imprimibles de 13
    bytes (`b'Q;JMQWdSJEORN'`, `b'qG^WqY|WNKsRR'`, `b'XBQTX^kZQLVYU'`,
    `b'x~Wlxb{nqLzik'`) y `'qujmqwjsjeorn'` en mod 26. 
    • **Frente 2 · Espejo 63 Tokens `dbbi` ↔ 63 Dígitos `agda`:** Los
    17 mapeos aritméticos deterministas $(v_{63} + k \cdot \text{agda}) \bmod 10$ ($k \in \{-1,0,1\}$) e
    índices de aparición alcanzaron como máximo `14/26` imprimibles (`53,8%`,
    `run=4` en `first_app1_m10(k=-1)`) frente al `26/26` (`100%`) de
    `agda`, descartando combinación lineal decimal directa. 
    • **Frente 3 · Tablero Génesis 14×14 (`det=-86, trace=7`), Espiral 91 Ceros y
      `M91`:** Verificados `101` unos / `91` ceros en espiral 192 y simetría
    exacta en los triángulos estrictos $\binom{14}{2}=91$: `triu(14, k=1)` posee **41 unos y 50
      ceros** (espejo exacto de 41 huérfanas / 50 pares de `dbbi`) y `tril(14, k=-1)`
    posee **53 unos y 38 ceros** (espejo de los 53 no-ceros de `R_col` y Fase 1), con 49 pares
    simétricos (`26` ambos-1, `23` ambos-0) y 42 asimétricos
    (`15`/`27`). Evaluados acoplamientos `M91`, muros `C04,C06,C10`,
    `eichia=[5,9,3,8,9,1]` (`s0='xvjxus'`, `M91='hntkoi'`), proyecciones espirales y
    `G@U14`/`G@Z14`. 
    • **Oráculo Criptográfico:** **2.243 passphrases únicas** (`471` strings,
    `119` bytes, `121` primarios con `479484matrixsumlistciaobellao` y
    `lastwordsbeforearchichoice`, digests `SHA-256`/`MD5`) totalizando **13.458
      evaluaciones AES** en `14,62s` (`15,69s` total) contra `ct_salphaseion.txt`,
    `ct_p32_trailing.txt` y `ct_cosmic.txt` + chequeo `SECP256K1` → **0 hits**.
    Script: `test_exp583_deterministic_dbbi_matrixsumlist_agda_genesis.py`.
  

  **EXP 584 · Plegado Gaussiano Exacto (`14×14` →
    `7×13`), Partición Diagonal de `G_offdiag`, Acoplamientos Biyectivos y
    Restitución de Ceros en `dbbi`**
  

    **Hipótesis:** El isomorfismo triple descubierto en EXP 583 entre los triángulos estrictos de
    `GENESIS_14X14` ($\binom{14}{2}=91$: `triu`=`41/50`,
    `tril`=`53/38`, `sym/asym`=`49/42`) y `dbbi`
    (`7×13`: `41` huérfanas/`50` pares, `53`
    no-ceros/`38` ceros en `R_col`, `26` bytes `agda` y `15`
    `'b'` en muros) junto con la matriz fuera-de-diagonal `G_offdiag` ($14\times 13$) partida por
    la diagonal principal (`trace=7`) codifica de forma determinista el canal de sustitución de ceros
    o la permutación exacta de `dbbi`/`s0`/`M91`.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación Monte Carlo (`/strict-compliance`):**
    `[CTRL 1a/1b]` verificados (Phase 2 racha=`648`, Phase 3.2 racha=`447`).
    `[CTRL 2]` cardinalidades exactas confirmadas (`triu=41/50`, `tril=53/38`,
    `sym/asym=49/42` con `26+23/15+27`, `muros_b=15/21`,
    `G_offdiag.shape=(14,13)`, `trace=7`). `[ABL 1]` sobre **10.000 matrices
      14×14 aleatorias** con 101 unos y traza 7: `P(triu=41 & tril=53)=249/10000 (0,0249)` y
    probabilidad conjunta simultánea
    `P(triu=41 & tril=53 & sym11=26 & asym10=15)=32/10000` (`p_emp=0,0032`,
    `p_theo=0,002775`); desviar el emparejamiento `r + (13-r)` rompe el ancho constante 13
    (`[26,12,12,12,12,12,12]`). 
    • **Sección [1] · Plegado Gaussiano (91 → 7×13) y Partición Diagonal
      (14×13 → 7×13):** Construidas **48 matrices binarias 7×13** (`triu`,
    `tril`, `trilT`, `sym` en 5 orientaciones
    `gauss_dir/revtail/tailfirst/reshapeC/reshapeF` + 28 particiones y operaciones booleanas de
    `G_offdiag` y `G_offdiag_col` sobre `diag1_rows=[1,8,9,10,11,12,13]` y
    `diag0_rows=[0,2,3,4,5,6,7]`) + 4 sumas enteras por mitades (`sum=94`). Hallazgo notable:
    `G_col_top7` reproduce exactamente **53/38** y `G_col_bot7` reproduce **41/50**;
    `G_diag1^diag0` y `G_col_diag0` dan **50/41**; `G_top7^bot7` da **38/53**; y
    `G_diag0_rows` / `G_top7^bot7rev` / `G_odd7` dan **42/49** y **49/42**.
    Correlaciones máximas con máscaras intrínsecas de `dbbi`:
    `sym_reshapeF vs mask_primes` (`r_row=-0,917`), `G_col_bot7 vs mask_primes`
    (`r_row=-0,871, r_col=-0,624`), `G_even7|odd7 vs mask_primes` (`r_row=+0,849`) y
    `G_diag1|diag0 vs mask_b` (`r_row=+0,798`). 
    • **Sección [2] · Acoplamientos Biyectivos Célula-a-Célula:** Ejecutadas las
    biyecciones preservadoras de orden (`row`, `col`, `gauss_dir`, `spiral`)
    entre `triu(41/50)↔dbbi_orphs(41/50)`, `tril(53/38)↔dbbi_Rcol_nonzero(53/38)`,
    `sym_11(26)↔lastwordsbeforearchichoice(26B)` y `asym_10(15)↔15 'b'` en muros
    `C04,C06,C10` sobre `dbbi`, `s0` y `M91`. 
    • **Sección [3] · Restitución de Ceros (`BigInt→Hex→ASCII`) y
      `matrixsumlist`:** Evaluadas sustituciones de ceros/restas sobre 91 dígitos (máx.
    `63,2%` imprimible, `run=6` en `sym_gauss_revtail:sub_1mM:row`), extracciones de
    subcadenas `41/50/53/38/49/42` (máx. `66,7%`, `run=4` en
    `triu_gauss_revtail:M==0(50):row`), cruces `col_sums(D*M)` vs `msl_bytes`
    (`100%` imprimibles de 13B como `b'gzyofkupqwlex'`) y productos
    `(M @ ABBA1.T) mod 2` (`7×8B` y `8×7b`, p.ej.
    `b'trxsrvb'`). 
    • **Oráculo Criptográfico:** **8.339 passphrases únicas** (`2.619`
    strings, `927` bytes, `205` primarios) totalizando **50.034 evaluaciones AES** en
    `107,25s` (`109,27s` totales) contra `ct_salphaseion.txt`,
    `ct_p32_trailing.txt` y `ct_cosmic.txt` (KDFs `sha256` y `md5`) +
    chequeo `SECP256K1` → **0 hits**. Script:
    `test_exp584_gauss_folding_triu_tril_14x14_to_7x13_dbbi.py`.
  

  **EXP 585 · Partición 4-Estados
    (`00:25, 11:28, 10:19, 01:19`), Nibble 4-Bit (`0..15`) y Solver Exacto $S_7 \times S_{13}$
    (Hungarian) en `G_offdiag` ↔ `dbbi`**
  

    **Hipótesis:** Al partir `G_offdiag` ($14\times 13 \to 7\times 13$) en `G_top7` y
    `G_bot7`, el par de bits `(G_top7, G_bot7)` particiona las 91 celdas en cuatro estados
    disjuntos exactos (`00:25` ↔ 25 `'b'`, `11:28` ↔ 28 tokens
    `{b*,e*}`, `10:19` y `01:19` ↔ 38 celdas `R_col==0` y 19 tokens
    únicos), mientras que el nibble de 4 bits `8*G_top7 + 4*G_bot7 + 2*G_diag1 + G_diag0` y una
    permutación global $S_7 \times S_{13}$ podrían alinear célula a célula los canales de
    `dbbi`, `s0` y `M91`.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación Monte Carlo $S_7 \times S_{13}$
      (`/strict-compliance`):** `[CTRL 1a/1b]` verificados (Phase 2 racha=`648`,
    Phase 3.2 racha=`447`). `[CTRL 2]` decodificadores nativos verificados (`agda`,
    `cfob`, `abba1`, `abba2`). `[CTRL 3]` invariantes exactos confirmados
    (`00=25`, `11=28`, `10=19`, `01=19`, `xor=38`,
    `d1/d0=50/41`). `[ABL 1]` mutación `agda[10]` rompe ASCII
    `26/26 → 12/26`; en **40 matrices aleatorias** `25/91` optimizadas sobre $S_7 \times
    S_{13}$, el matching aleatorio contra `mask_b` alcanza `mean=79,05`, `std=1,45`,
    `max=83/91`. 
    • **Sección [1] · Partición 2-Bit (`0..3`) y Nibble 4-Bit
      (`0..15`):** Verificada la partición exacta `00:25`
    (`'ifbcegbhhbabfbcgbgbdcibeb'`), `01:19` (`'dabibegbefbcecffeae'`),
    `10:19` (`'bhbbihbebehdbffefbg'`), `11:28`
    (`'bbceehggegebehfhfcdcbgeebige'`) y diagonal `diag2`
    (`00:19, 01:20, 10:30, 11:22`; `diag_xor=50/41`). `470/5040` permutaciones de fila
    de `G_bot7` preservan `(25,28,19,19)`. El nibble `nibble4` activa `10`
    valores en `0..15` por solapamiento de filas (`{0,1,2,6,7,8,9,11,14,15}`), mientras
    `nibble4_col` activa los `16` completos. Correlaciones máximas:
    `diag2 vs d19` (`r_col=+0,604`), `state2 vs d19`
    (`r_row=+0,600, r_col=+0,543`) y `nibble4 vs d19`
    (`r_row=+0,569, r_col=+0,562`). 
    • **Sección [2] · Solver Exacto $S_7 \times S_{13}$ (Hungarian) y Combinaciones:** La
    búsqueda exacta sobre los `5.040` $P_r \in S_7$ × `linear_sum_assignment`
    ($13\times 13$) obtiene `79/91 (86,81%)` en los cuatro canales individuales (`00↔b` con
    `z_vs_MC=-0,03`, `xor↔Rcol0`, `11↔tok2_heads`,
    `11↔tok2_tails`, `d0↔orph`), `191/273 (69,96%)` en `joint3` y
    `250/364 (68,68%)` en `joint4` (debido al solapamiento intrínseco de
    `mask_b` y `tok2_heads` en `dbbi` frente a la disyunción de `00`
    y `11`). Extracciones `BigInt→Hex→ASCII` alcanzan máx. `75,0%` en
    subcadenas de estado (`b'JUG9\xd5\xd7mp'`) y `63,2%` en 91 dígitos
    (`D2G_joint4:n4:(d19+N)%10`); combinaciones directas 2-bit/4-bit (`+`, `-`,
    `^`, hex, base-36, base-4, `matrixsumlist`) producen hasta `91/91` imprimibles
    (`b'eeeidfbj...'`). 
    • **Sección [3] · Oráculo Criptográfico:** Evaluadas **3.145 passphrases
      únicas** (`1.024` strings, `124` bytes, `103` primarios) = **18.870
      evaluaciones AES** en `48,83s` (`60,34s` totales) contra `ct_salphaseion.txt`,
    `ct_p32_trailing.txt` y `ct_cosmic.txt` + chequeo `SECP256K1` → **0 hits**.
    Script: `test_exp585_genesis_2bit_4bit_nibble_and_permutation_solver.py` | Log:
    `out_exp585.txt`.
  

  **EXP 586 · Tres Pilares Deterministas: Procedimiento
    `matrixsumlist` (`dbbi`/`faed`), Ruptura `91→70/64/63/21`, Hensel
    2-Ádico y Reducción Reticular LLL**
  

    **Hipótesis:** Aplicando el procedimiento exacto de concatenación de sumas de Fase 3.1/3.2
    (`matrixsumlist = 6108766549978798108108736759668`) a `dbbi`, `clean70` y
    `faed`, rompiendo los 91 caracteres en `70 = 91 - 21` ($\binom{13}{3}=286$ combinaciones),
    `64`, `63` y `21` (Base-9, Biyectiva-9, Base-10 y Hex), y aplicando
    inyección de ceros (`0`) asistida por Hensel 2-ádico ($10^m \equiv 0 \pmod{2^m}$) y LLL
    hacia ASCII `0x6c6c...`, emergerá texto plano legible o la clave AES.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación (`/strict-compliance`):** `[CTRL 1]`
    verificados (Phase 2 racha=`648`, Phase 3.2 racha=`447`, Phase 3 racha=`4.090`).
    `[CTRL 2]` nativos verificados (`agda`, `cfob`, `abba1`,
    `abba2`, `p3[6:35]`=`b'ourfirsthintisyourlastcommand'` [70d en Base-10],
    `M91[:52]`=`131d` en Base-9,
    `GENESIS_14X14`=`6108766549978798108108736759668`). `[CTRL 3]` en `agda`
    corrupto (`[6,31,51]` de `'0'→'2'`, `12/26` ASCII): tanto **Hensel
      2-Ádico** (`80` nodos) como **LLL** (`row=55`) recuperaron exactamente
    `[6, 31, 51]` → **26/26 ASCII** (`b'lastwordsbeforearchichoice'`).
    `[ABL 1]` aleatorio 63d da `0` soluciones en Hensel/LLL. 
    • **Prueba 1 · Regla `matrixsumlist` sobre `dbbi`, `clean70` y
      `faed`:** Evaluadas **288 reglas** (`254` decimales únicas) en `dbbi`
    (`7×13, 13×7`), `clean70` (`7×10, 10×7, 14×5`) y
    `faed` (`19×30, 30×19, 15×38, 10×57`) para mapeos `1..9`,
    `0..8`, `primes` y `mod2` (`rsum`, `csum`, `r+c`,
    `c+r`, `total`, `alt_rc`), incluyendo cruces con `479484` y
    `ciaobellao`; `int(s_dec)→bytes` no produjo ASCII legible largo (máx.
    `3/3` bytes `b'X<F'`, `b'[2P'`). 
    • **Prueba 2 · Ruptura `91→70/64/63/21`:** Evaluadas **3.984 decodificaciones**
    sobre `clean70`, las `286` combinaciones $\binom{13}{3}$ (`70` y `21`),
    `150` rebanadas contiguas de `dbbi` (`70:22, 64:28, 63:29, 21:71`) y
    `130` filtradas por muros (Base-9, Biyectiva-9, Base-10, Hex directo). Máximos ASCII por longitud:
    `L=70` `91,4%` (`hex19` `comb3_drop(1,2,9)`, `lo=4`),
    `L=64` `90,6%` (`dbbi[23:87]:hex19`, `32B`, `lo=10`),
    `L=63` `56,0%` (`c70_4610[4:67]:bij9_19`), `L=21` `88,9%`
    (`c70canon[11:32]:b10_08`). 
    • **Prueba 3 · Inyección de Ceros (`0`), Hensel 2-Ádico y LLL:** **3.A**
    (`230` casos letras/pares/19 tokens): máx. `57,9%` (`22/38`,
    `dbbi91:cf->0`, `lo=8`). **3.B** (curva posición-a-posición y
    `4.095`/`2.415` pares): `dbbi91(1..9)` base `42,1%` → singles
    máx. `55,3%` (`mean=43,3%, std=5,2%`), pares máx. `68,4%` en
    `(19,30)`; `clean70(0..8)` base `58,6%` → singles máx.
    `69,0%` (`i=16`), pares máx. `79,3%` (`lo=6, run=9`) en
    `(16,43)`. **3.C**: Hensel 2-Ádico DFS (`w≤9` `a..z`,
    `w≤5` imprimibles) + Beam (`500`) y LLL (`0x6c`) dan **0 soluciones** 100%
    ASCII en `dbbi`, `clean70` y `tok63` (rachas LSB máx. Hensel:
    `15/37` `a..z` / `22/38` imprimibles; mejor LLL: `20/37` imprimibles en
    `dbbi91(0..8)` sin vector binario `{0,1}`). 
    • **Sección [4] · Oráculo Criptográfico:** Evaluadas **5.124 passphrases
      únicas** (`1.585` strings, `825` bytes, `52` primarios) = **30.744
      evaluaciones AES** en `62,66s` (`83,15s` totales) contra `ct_salphaseion.txt`,
    `ct_p32_trailing.txt` y `ct_cosmic.txt` + chequeo `SECP256K1` → **0 hits**.
    Script: `test_exp586_three_pillars_msl_truncation_and_zero_lll_hensel.py` | Log:
    `out_exp586.txt`.
  

  **🚫 LEY DEFINITIVA DE CIERRE (EXP 586 · FIN DE LA RECURSIVIDAD
    BIGINT SOBRE `dbbi`)**
  

    Se declara **100% CERRADA Y REFUTADA MATEMÁTICAMENTE** toda conversión
    `BigInt → Hex → ASCII` sobre `dbbi` (Base-10, Base-9, Base-9 Biyectiva,
    truncamientos `70/64/63/21` e inyección de ceros `'0'`).
  
  

    • **Prueba Exacta:** El solver por **2-Adic Hensel Lifting**
    (`10m ≡ 0 (mod 2m)`) y **Reducción Reticular LLL Entera**
    recuperó al 100% el control `agda` corrupto
    (`[6,31,51] → b'lastwordsbeforearchichoice'` en `80` nodos / `LLL row=55`), y
    demostró que existen **0 soluciones** para `dbbi`, `clean70` y `tok63`
    (curva de sensibilidad `mean = 43.3%`, ruido plano; `0` vectores binarios LLL;
    `5.124` passphrases / `30.744` evals AES → `0 hits`). 
    • **REGLA INVIOLABLE: PROHIBIDO volver a probar conversiones
      `BigInt → bytes` sobre `dbbi` en futuros experimentos.**
  

  **EXP 587 · Auditoría Forense de `P3` y
    `P4` (Decodificador Exacto en 15 Líneas) y Mecanismos Reales sobre `dbbi` (91) /
    `faed` (570)**
  

    **Hipótesis:** Inspeccionando exactamente cómo se decodifican `P3` y `P4` en
    `sopa_salphaseion_cruda.txt` (`split("z")`) y aplicando sus mecanismos reales (y el de
    `M91` en Fase 3.2) sobre `dbbi` (91), `faed` (570) y sus cruces contra
    `P0/P3/P4` —cumpliendo estrictamente la Ley de Cierre sin `BigInt → bytes` en
    `dbbi`— emergerá estructura léxica o la clave AES.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación (`/strict-compliance`):** `[CTRL 1]`
    verificados (Phase 2 racha=`648`, Phase 3.2 racha=`447` con `VIC149` exacto, Phase
    3 racha=`4.090`). `[CTRL 2]` ejecutado el bloque exacto de **15 líneas Python**
    verificando `agda`, `cfob`, `abba1`, `abba2`, `P3`,
    `P4`, `salph_ct==ct_salphaseion.txt` (96B) y `VIC149→M91` (91 chars,
    `QG=-5,133`). `[ABL 1]` mutar `abba2[0]` rompe `'enter'`
    (`b'\xe5nter'`); barajar `VIC149` hunde QG de `-5,133 → -7,741`; baseline
    aleatorio VIC (`200` shuffles): `L=91 mean=-8,057 max=-7,245` |
    `L=570 mean=-8,052 max=-7,706`. 
    • **Sección [1] · Anatomía Forense Exacta de `P3` y `P4`
      (Aclaración de Origen de `M91`):** En `sopa_salphaseion_cruda.txt`
    (`1.075` chars), `P3` (**len=98**, alfabeto `49` chars) es `'shabef'`
    (`[0:6]`) + `'ourfirsthintisyourlastcommand'` (`[6:35]`, **ASCII plano literal sin
      cifrar**) + `H1[:-1]` (`[35:98]`, 63 chars Base64 cuyo carácter #64 es la
    `'z'` consumida por `split("z")`). `P4` (**len=116**, NO 91; alfabeto
    `47` chars) es `abba2` (`[0:40]`, `a=0,b=1 → 'enter'`) +
    `H2` (`[40:104]`, 64B Base64 que unida a `H1` forma
    `ct_salphaseion.txt`) + `'shabefanstoo'` (`[104:116]`, **ASCII plano literal**).
    **Corrección verificada:** `M91`
    (`incaseyoumanagetocrackthistheprivatekeysbelongtohalf...`, 91 chars) **NO** está en
    `P4` de la sopa, sino que proviene de los **149 dígitos VIC de `ct_phase32.txt`**
    decodificados por Straddling Checkerboard (`FUBCDORA.LETHINGKYMVPS.JQZXW`, escapes `1,4`). 
    • **Sección [2] · Mecanismos Reales sobre `dbbi` (91) y `faed` (570) +
      Cruces `P0 ↔ P3/P4`:** Evaluadas `648` decodificaciones VIC Straddling Checkerboard
    en `dbbi` y `faed` (máx. `QG=-7,141` en `dbbi_19:vic10(6,8)`,
    dentro del ruido aleatorio); Running-Key contra `23` claves (`P3, P4, H12, M91, S91, abba2`) y
    `480` ventanas de `faed-dbbi` en mod 26 (máx. `QG=-8,098`) y mod 10/9 →
    VIC (máx. `QG=-7,315`); proyecciones binarias `abba` 8b/7b/6b-Base64 (máx. 7b
    `100%` `b'Jvuoi{W>>_^_='` sin texto léxico ni `Salted__`); y
    `66` cruces byte/XOR/add/sub (`P0 vs P3+z+P4`, `dbbi vs P4/H12/CT`,
    `faed vs P3/P4/dbbi/CT`, máx. `61,5%` imprimible en `dbbi_raw^H12[:91]`,
    `run=12`). 
    • **Sección [3] · Oráculo Criptográfico:** Evaluadas **3.968 passphrases
      únicas** (`2.170` strings, `104` bytes, `24` primarios + cruces
    `shabef`) = **23.808 evaluaciones AES** en `24,72s` (`40,82s` totales) contra
    `ct_salphaseion.txt`, `ct_p32_trailing.txt` y `ct_cosmic.txt` + chequeo
    `SECP256K1` → **0 hits**. Script:
    `test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling.py` | Log: `out_exp587.txt`.
  

  
    🧬
    
      ANATOMÍA EXACTA DE
        `sopa_salphaseion_cruda.txt` (1.075 CHARS) Y DECODIFICADOR EXACTO EN 15 LÍNEAS
      Descomposición integral char-a-char verificada (EXP 587)
        · Simetría de inyección binaria `abba1` (`matrixsumlist`) &
        `abba2` (`enter`)
    
  

  
    **Simetría Estructural Descubierta (Inyección Binaria en
      Mitad de Flujos):**
    

      • En `P3+z+P4`, el bloque binario `abba2` (`40` chars →
      `'enter'`) está insertado exactamente entre las dos mitades Base64 de
      `ct_salphaseion.txt`: `H1 (64) + abba2 (40) + H2 (64)`. Al extraer `abba2`,
      `H1 + H2` forma el bloque continuo de **128 bytes Base64**. 
      • Exactamente con la misma arquitectura, en `P0` el bloque binario `abba1`
      (`104` chars → `'matrixsumlist'`) está insertado en medio del flujo
      `a..i`: `dbbi (91) + abba1 (104) + faed (570)`. Al remover `abba1`,
      `dbbi + faed` se sueldan en un flujo continuo único de **`S661` = 661 chars** (y
      tras remover los 21 muros `C04, C06, C10` de `dbbi`, exactamente **640 chars** =
      64×10 = 80×8).
    
  

  **1. Código Python Exacto en 15
    Líneas (Decodifica `sopa_salphaseion_cruda.txt` + `VIC149 → M91`):**
  `P0, AGDA, CFOB, P3, P4 = RAW_SOUP.split("z")                       # lens: 765, 63, 29, 98, 116
trans = str.maketrans("abcdefghio", "1234567890")                   # a..i->1..9, o->0
agda_txt = bytes.fromhex(hex(int(AGDA.translate(trans)))[2:]).decode()  # -> lastwordsbeforearchichoice
cfob_txt = bytes.fromhex(hex(int(CFOB.translate(trans)))[2:]).decode()  # -> thispassword
abba_dec = lambda s: bytes(int(s.replace("a","0").replace("b","1")[j:j+8],2) for j in range(0,len(s),8)).decode()
abba1_txt, abba2_txt = abba_dec(P0[91:195]), abba_dec(P4[:40])      # -> matrixsumlist, enter
p3_tag, p3_hint, h1_63 = P3[:6], P3[6:35], P3[35:]                  # -> shabef, ourfirsthintisyourlastcommand, H1[:-1]
h2_64, p4_tag = P4[40:104], P4[104:]                                # -> H2 (64B B64), shabefanstoo (literal)
salph_ct = base64.b64decode(h1_63 + "z" + h2_64)                    # == ct_salphaseion.txt (96B OpenSSL)
# M91 NO esta en P4 (116B): se decodifica de VIC149 (149 digs en ct_phase32.txt) con tablero VIC:
vic = {'0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
       '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
       '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W'}
i, m91 = 0, []
while i < len(VIC149): k = VIC149[i:i+2] if VIC149[i] in "14" else VIC149[i]; m91.append(vic[k]); i += len(k)`

  
*2. Tabla Anatómica Completa (14 Segmentos):*
    movida a la vista principal, debajo de **LOS CANDADOS**.

  **EXP 588A · Flujo Continuo `S661 = dbbi + faed` sin
    `abba1`: Tokenización en Frontera 91, Reducciones `640 / 658 / 660` y Alineamiento
    Deslizante**
  

    **Hipótesis:** Al extraer el bloque binario inyectado `abba1` (`104` bits →
    `matrixsumlist`) de `P0`, `dbbi` (`91`) y `faed`
    (`570`) se sueldan en un flujo continuo `S661` de `661` caracteres
    `a..i` cuya tokenización por escapes, reducciones dimensionales exactas
    (`640 = S661 - 21` muros, `658 = 14×47`, `660`) y alineamiento deslizante
    podrían revelar estructura lingüística o la clave AES.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación (`/strict-compliance`):** `[CTRL 1]` Phase 2
    racha=`648`, Phase 3.2 racha=`447` (`VIC149`), Phase 3 racha=`4.090`.
    `[CTRL 2]` Sopa `1.075B` decodificada (`abba1`, `abba2`,
    `H1+H2 == ct_salphaseion.txt`). `[ABL 1]` Mutación `abba1[0]` rompe
    `'matrixsumlist'` (`b'\xedatrixsumlist'`); MC `200×` en `S661`:
    `IC13=0,1167±0,0022`, `max_match=19,95±1,30 (max=24)`,
    `max_LCS=4,49 (max=7)`, `max_cdiff9=5,54 (max=8)`. 
    • **Sección [1] · Frontera 91 y Tokenización de `S661`:** Empalme
    `dbbi[-5:]+faed[:5] = 'eeabefaedg'` (cruce `'ef'`). Sobre `S661`,
    `2-esc(b,e)` produce exactamente **`532 = 14×38 = 28×19` tokens**
    (`63 + 469`, `delta=0`, **25 tokens únicos**, top IC periódico en
    `p=19: 0,1005`); `2-esc(g,i)=515` (`delta=0`);
    `4-esc(b,e,g,i)=429 = 33×13` (`uniq=41, delta=0`); híbrido
    `dbbi(b,e)+faed(g,i)=499`; y pares con cruce `e|f→'ef'` (`delta=+1`):
    `(e,g)=511`, `(e,h)=539`, `(e,i)=526`. `216` decodificaciones VIC sobre
    `S661` dan máx. `QG=-7,715` (ruido). 
    • **Sección [2] · Reducciones `640 / 658 / 660` y Deslizamiento
      `dbbi ↔ faed`:** `S640` (`S661 - 21` muros) da
    `tok(b,e,g,i)=416 = 32×13 = 16×26` (`c4610`), sumas `matrixsumlist`
    máx. `QG=-7,433` y `80B` paridad/primos vs CT máx. `56,2%`
    (mín. entropía `5,750`). `S658` (`S661 - 3` `'a'`s
    `[16,44,88] → 14×47`) da `max |r| vs GENESIS_14X14 = -0,5450` (igual que quitar 3
    chars iniciales/finales). Barrido completo `S660` máx. `IC=0,1327`
    (`idx=112 'd', p=66`). Alineamiento deslizante `dbbi ↔ faed`:
    `max_match=19/91 (z=-0,72)`, `LCS=5 ('ibfbf', z=+0,84)`, `max_cdiff9=5 (z=-0,77)`,
    dentro del baseline MC. 
    • **Sección [3] · Oráculo Criptográfico:** Evaluadas **2.100 passphrases
      únicas** = **12.600 evals AES** en `14,45s` (`40,42s` totales) +
    `SECP256K1` → **0 hits**. Script:
    `test_exp588a_s661_continuous_dbbi_faed_without_abba1.py` | Log: `out_exp588a.txt`.
  

  **EXP 588B · Auditoría Forense y Ejecución Determinista
    de la Regla Literal `shabef` + `ourfirsthintisyourlastcommand` + `enter` +
    `shabefanstoo`**
  

    **Hipótesis:** Las etiquetas literales `shabef` y `shabefanstoo` que enmarcan
    `H1 + abba2('enter') + H2` en la sopa ordenan aplicar `SHA-256` (hex minúscula, como en
    Fases 1, 2, 3.1 y 3.2) antes de concatenar pistas/respuestas o usar sus keystreams SHA-256 (`64` hex /
    `~78d` / cadena `9×64=576`) para desbloquear `dbbi` (91) y `faed`
    (570).
  
  

    **Hallazgos Clave:** 
    • **Controles y Ablaciones (`/strict-compliance`):** `[CTRL 1/2]` Fases 0, 1, 2
    (`648`), 3 (`4.090`) y 3.2 (`447`) verificadas junto con los decodificadores
    nativos de la sopa (`96B`, salt `3ab585348552415d`). `[ABL 1]` Falsabilidad de
    `shabef`: `8/8` variaciones sin SHA-before hex-lowercase + KDF `sha256` fallan en
    `ct_phase2`/`ct_phase32`; mutación `AGDA[0]` rompe
    `26/26 → 13/26`. `[ABL 2]` Baseline MC `200×`:
    `L=91 XOR max=0,538, VIC_QG max=-7,294` | `L=570 XOR max=0,609, VIC_QG max=-8,010`. 
    • **Sección [1] · Invariantes Forenses de Encuadre:** Encuadre sin Base64
    `'shabef'+'ourfirsthintisyourlastcommand'+'enter'+'shabefanstoo' = 52B == len(M52)`; suma de los 6 tokens
    nombrados sin `'shabef'`
    (`matrixsumlist + lastwordsbeforearchichoice + thispassword + ourfirsthintisyourlastcommand + enter + anstoo`)
    = `91B == len(dbbi) == len(M91)`; escala hex `9×64 = 576` (exceso
    `6 == len('shabef')` sobre `faed=570`). 
    • **Secciones [2A/2B/2C] · Operador `shabef/shabefanstoo` y Keystreams sobre
      `dbbi`/`faed`:** Generadas combinaciones con `49` tokens canónicos,
    `855` pares `(hint, ans)` y `17` cadenas multi-token
    (`str=9.264, bytes=637`). Sobre `dbbi` y `faed` se evaluaron `62`
    keystreams SHA-256 (`620` Byte XOR, `1.612` Sub/Add, `1.984` VIC con máx.
    `-7,448 ≤ -7,294` ruido, `744` Mod26 con máx. `-8,204`, `23`
    BigInt parciales máx. `58,3%`, `37` Nibbles máx. `62,2%`; los XOR
    `100%` en `faed(ltr):xor:dec` son identidad de rango ASCII
    `'a'..'i' ^ '0'..'9' → 'P'..'_'`). 
    | Log: `out_exp588b.txt`.
  

  **EXP 589 · Síntesis de 3er Orden: `K91_soup` (6
    Bloques = 91 Chars), Traducción `0..9 ↔ o,a..i` (`shabef = sha256`) y Grillas
    `532` Polybius / `429` (`33×13`)**
  

    **Hipótesis:** (1) Los 6 bloques decodificados de `sopa_salphaseion_cruda.txt` suman
    exactamente `91` caracteres (`13+26+12+6+29+5 = 91 == len(dbbi)`), permitiendo acoplamiento
    directo `7×13` y permutaciones `6! = 720` contra `dbbi`; (2)
    `shabef` codifica literalmente `sha256` vía `0..9 → o,a..i`
    (`bef = 256`), regla aplicable antes/después de hashing a respuestas y dígitos
    hex/decimales; (3) los `532` tokens de `2-esc(b,e)` sobre `S661` poseen exactamente
    `25` símbolos únicos mapeables a Polybius `5×5` (`14×38`,
    `28×19`) junto con `4-esc = 429` (`33×13`) y acoplamientos
    `faed ↔ 6×K91_soup / H576_d2l`.
  
  

    **Hallazgos Clave:** 
    • **Controles y Ablaciones (`/strict-compliance`):** `[CTRL 1/2]` Phase
    2=`648`, Phase 3=`4.090`, Phase 3.2=`447`, sopa `1.075B`,
    `sum(6 bloques)=91`, `2-esc(b,e)=532` (25 únicos) y `4-esc=429` verificados.
    `[ABL 1]` MC `200×` calibrado (incl. baseline apples-to-apples `532_ETA`):
    `K91_QG=-8,670±0,172 (max=-8,071)`, `532_AZ=-9,145 (max=-9,007)`,
    `532_ETA=-7,181 (max=-6,833)`, `532_IC19=0,0922 (max=0,1007)`,
    `570_QG=-8,774 (max=-8,551)`. 
    • **Sección [1] · `K91_soup` (7×13) y 720 Permutaciones:** En
    `K91_soup` (`matrixsumlist` en `R0`, `lastwordsbeforearchichoice` en
    `R1..R2`), las máscaras de `dbbi` extraen
    `walls_c4610_row(21)='isiwreciipsrfuriylmnt'`, `eichia_col(6)='imuilt'`,
    `25 'b'='atisilwrecictpsrefrtyatne'` y `clean70_c4610='matrxumlst...comadener'`. Ni el
    acoplamiento canónico (`sub26_08=-8,69`, `ord_sub_08=-8,40`) ni ninguna de las **720
      permutaciones** (máx. match `10/91`; máx. mod-26 `QG=-8,190, z=+2,79`,
    inferior al máx. aleatorio `-8,071`) producen palabras inglesas ≥4 letras. 
    • **Sección [2] · `shabef = sha256` y Traducción
      `0..9 ↔ o,a..i`:** Verificado `'sha256'→'shabef'`,
    `'479484'→'dgidhd'` y `MSL_DEC(31d)→'faohgffediighgihaohaohgcfgeiffh'`. Evaluados
    `42` términos canónicos (`0` coincidencias `dbbi/faed` en
    `dec_d2l`) y `11.550` combinaciones `(hint, ans)` bajo
    `0..9 ↔ o,a..i` antes y después de SHA-256. 
    • **Sección [3] · Grillas `532`/`429`/`416` y
      `faed ↔ 6×K91 / H576_d2l`:** En `532` tokens, `28×19` da
    `IC=0,1005` (`z=+2,66` vs `MC=0,0922`, `max=0,1007`). Sobre
    `1.344` lecturas Polybius `5×5` (112 alfabetos × 12 lecturas), el máximo
    keyword/AZ es `QG=-7,548` (`fdesc:causality_J:7x76_bou`) y el máximo
    `ETAOIN` es `QG=-7,041` (`fdesc:ETAOIN_J:14x38_col`, solo `z=+1,21` vs
    su baseline calibrado `MC_ETA=-7,181, max=-6,833`; `0` palabras ≥4 letras). En
    `faed (570) ↔ 6×K91_soup / H576_d2l` (offsets `0, 3, 6`): máx. match
    `71/570`, máx. mod-26 `QG=-8,600 (z=+2,02` vs `max_MC=-8,551`). 
    • **Sección [4] · Oráculo Criptográfico:** Evaluadas **4.723 passphrases
      únicas** = **28.338 evals AES** en `32,68s` (`61,81s` totales) contra
    `ct_salphaseion.txt`, `ct_p32_trailing.txt` y `ct_cosmic.txt` +
    `SECP256K1` → **0 hits**. Script:
    `test_exp589_k91_soup_6blocks_sha256_bef_and_s661_532tokens.py` | Log: `out_exp589.txt`.
  

  
    🧭
    
      AUDITORÍA CONSOLIDADA ·
        REGLA DEFINITIVA `shabef = sha256` Y EL GRAN EMBUDO FINAL SOBRE `dbbi` &
        `faed`
      Consolidación verificada bajo
        `/strict-compliance`: cierre irreversible de 4 familias refutadas y ejecución exhaustiva de
        las 3 posiciones deterministas supervivientes (EXP 590A / 590B / 590C)
    
  

  
    **🔑 REGLA LÉXICA RESUELTA AL 100% (PROHIBIDO TRATAR
      `shabef` COMO PALABRA DESCONOCIDA):** 
    • **`shabef` = `sha256`** mediante la traducción literal de la sopa
    `a..i → 1..9` (`b=2, e=5, f=6` ⇒ `sha` + `256`). Verificado en
    EXP 588B y EXP 589. 
    • **`shabefanstoo` = `sha256 ans too`** (*apply sha256 to the answer too*): orden
    explícita de aplicar `SHA-256` (hex minúscula) también a la respuesta/componente
    final antes de abrir el candado, en consistencia exacta con Fases 1, 2, 3.1 y 3.2.
  

  
    
      **🚫 GRAN EMBUDO ·
        VÍAS 100% CERRADAS Y REFUTADAS**
      
        
- **`BigInt → Hex → ASCII` sobre `dbbi` (EXP
            586):** Refutado matemáticamente por **2-Adic Hensel Lifting** y **reducción reticular
            LLL** (`0` soluciones en `dbbi`, `clean70` y `tok63` frente al
          control `agda` corrupto recuperado al 100% en 80 nodos / `LLL row=55`).
        
- **Hill-Climbing / Simulated Annealing libre sobre 63 tokens y
            *word-stepping* en `texto.txt` (EXP 578–582):** Descartado por sobreajuste
          estadístico demostrado por ablación contrafactual (tokens barajados logran
          `QG=-5,354`; dígitos aleatorios `1..9` en `texto.txt` logran
          `QG=-4,837` vs `EXP 582` `-4,779`).
        
- **Permutaciones $S_7 \times S_{13}$ sobre triángulos Génesis
            $14\times 14$ (EXP 585):** Refutado por solver exacto Hungarian (`79/91 = 86,81%`,
          **`z = -0,03`** frente a baseline Monte Carlo `mean=79,05 ± 1,45`,
          `max=83/91`).
        
- **Vigenère / Running-Key directo en `A..Z` contra `M91` o
            `K91_soup` (EXP 587 & EXP 589):** Refutado sobre `M91`
          (`max QG=-8,098`) y sobre `K91_soup` + las `720` permutaciones de los 6
          bloques (`max QG=-8,190`, inferior al máximo aleatorio `MC=-8,071`,
          `0` palabras ≥4 letras).
      
    

    
      **🎯 LAS 3 POSICIONES
        DETERMINISTAS SUPERVIVIENTES (EJECUTADAS EN EXP 590A/B/C)**
      
        
- **Posición 1 (`EXP 590A`) · Derangement
            ℤ10 sobre `VIC149` (91 celdas):** Desplazamiento sin puntos fijos en
          ℤ10 (dígitos `1..9` sin `0`) aplicado sobre las **91
            celdas/tokens del tablero `VIC149` de Fase 3.2** (que decodificó a `M91`,
          también de longitud 91) + re-tokenización de `dbbi`/`faed`.
          *Resultado:* `2.915` passphrases → `0 hits`.
        
- **Posición 2 (`EXP 590B`) · Fraccionamiento Ternario /
            Trifid:** `9 = 32 ⇒ 2` trits por símbolo en `0..8`, donde
          `faed` mide `570 × 2 = 1.140 = 3 × 380` trits exactos → **380
            símbolos Base-27** (y `dbbi` `91 × 2 = 182` trits), Bifid/Trifid y
          `GF(3)`. *Resultado:* `2.500` passphrases → `0 hits`.
        
- **Posición 3 (`EXP 590C`) · Operador Infix
            `dbbi [matrixsumlist] faed`:** Acoplamiento por dimensiones exactas compartidas en
          `P0`: **`19`** diagonales/tokens de `dbbi` ↔ `19×30`
          de `faed`, y **`7×10`** de `clean70` ↔ `57×10`
          de `faed` (apilación `64×10 = 640`) + cadena completa de la sopa.
          *Resultado:* `79.360` passphrases → `0 hits`.
      
    
  

  **EXP 590A · Posición 1: Derangement en ℤ10
    (`1..9` sin `'0'`) sobre las 91 Celdas del Tablero `VIC149` (`M91`) y
    Re-tokenización de `dbbi` / `faed`**
  

    **Hipótesis:** Dado que `dbbi` (91) y `faed` (570) usan exclusivamente
    `1..9` (`a..i`) sin `0` (`'o'`), todo dígito actúa como un
    desplazamiento sin puntos fijos (*derangement*) en ℤ10 sobre las 91 celdas
    `(row_k, col_k)` del tablero `VIC149` de Fase 3.2 (que decodificó a `M91`,
    longitud 91) o sobre la restauración de `'0'`s en `dbbi`/`faed` antes de
    decodificar con `VIC_TABLE_32`.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablaciones (`/strict-compliance`):** `[CTRL 1/2]`
    `ct_phase2=648`, `ct_phase3=4.090`, `ct_phase32=447` con extracción
    dinámica de `VIC149` (`149d → T_91 == M91`, `QG=-5,133`,
    distribución `R0=33, R1=49, R4=9`); `VIC_28=28`, `VIC_26=26`, sopa
    `1.075B` verificada. `[ABL 1/2]` Mutar `VIC149[0]` rompe longitud
    (`92!=91`); shuffle hunde `QG=-5,133 → -8,136`; MC `200×` calibrado:
    `A_col=-8,464 (max=-7,716)`, `B_28=-8,737 (max=-8,040)`,
    `B_26=-8,797 (max=-8,293)`, `C_91=-8,246 (max=-7,318)`, `C_570=-8,284 (max=-7,970)`
    y ablación específica `C_c4=-7,814 (max=-7,537)`. 
    • **Parte A · Shifts de Columna ℤ10 / ℤ8 sobre `T_91`:**
    Evaluadas `162` variantes (`9` claves `dbbi` × `9` modos de
    borde/escape × `±`): máx. `QG=-7,923` (`z=+2,04`, inferior a
    `MC max=-7,716`) en `A1b_nodot_26:sub:dbbi_08`, `0` palabras ≥4 letras. 
    • **Parte B · Shifts Conjuntos en Tabla VIC (28 celdas / 26 letras):** Evaluadas `84`
    variantes de 28 celdas (máx. `QG=-7,946`, `z=+3,57` en
    `VIC28_row:sub28:tok63_dec19_cyc91`, `0` palabras) y `228` de 26 letras
    (máx. `QG=-8,093`, `z=+3,56` en `VIC26_brief:add26:tok63_dec19_63`,
    `0` palabras). 
    • **Parte C · Re-tokenización ℤ10 → `VIC_TABLE_32`:**
    Evaluadas `675` cortas (`91/149`) y `850` largas (`570/661`). Mejor
    corta: `dbbi_col19:add10:enter:ord08m10` (`0=7`, `QG=-7,303`, `0`
    palabras). En largas, `faed_col30_19:rev10:const_4` (`0=49`, `QG=-7,621`) queda
    descartado como artefacto del alfabeto reducido (`O,A,R,D,F` de Fila 0 sin escape `4`) por
    `C_c4 max=-7,537`. 
    • **Oráculo Criptográfico:** Evaluadas **2.915 passphrases únicas** = **17.490
      evals AES** en `33,21s` (`54,86s` totales) contra `ct_salphaseion.txt`,
    `ct_p32_trailing.txt` y `ct_cosmic.txt` + `SECP256K1` → **0 hits**. Script:
    `test_exp590a_vic149_checkerboard_z10_derangement_on_m91_and_dbbi.py` | Log:
    `out_exp590a.txt`.
  

  **EXP 590B · Posición 2: Fraccionamiento Ternario Base-3, Bifid
    Base-9, Trifid Base-27 (`faed` 1.140 trits = 3×380) y Aritmética `GF(3)`**
  

    **Hipótesis:** Al ser `9 = 32` (`2` trits por dígito
    `0..8`), `faed` (`570 × 2 = 1.140 = 3 × 380` trits exactos) y
    `dbbi` (`91 × 2 = 182` trits) permiten agrupación directa en **380
      símbolos Base-27** (`A..Z_`), cifrados clásicos fraccionados **Bifid** (Base-9) /
    **Trifid** (Base-27) de Delastelle y aritmética modular `GF(3)` frente a `M91` /
    `K91_soup`.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y MC `200×` (`/strict-compliance`):**
    `[CTRL 1/2]` AES (`p2=648, p3=4.090, p32=447`; ablaciones raw/MD5 → `None`) y
    sopa `1.075B` verificados. `[CTRL 3]` Roundtrips sintéticos: Trifid `P=19`
    recupera `IC27: 0,0386 → 0,0691` (`QG=-5,07`, `380/380`; ablación
    `P=15 → 0,0372`) y Bifid `P=15` `0,0384 → 0,0712` (ablación
    `P=10 → 0,0350`). Baselines `IC_27` (teórico `0,0370`):
    `faed_dir=0,0381 (max=0,0402)`, `faed_maxP=0,0389 (max=0,0418)`,
    `dbbi60_dir=0,0464 (max=0,0633)`, `dbbi60_maxP=0,0534 (max=0,0644)`,
    `c70=0,0451 (max=0,0609)`, `s661=0,0378 (max=0,0401)`,
    `gf3_90=0,0368 (max=0,0542)`. 
    • **Sección [1] · Agrupación Directa (3 trits → Base-27):** `faed`
    (`208` configs): máx. `IC_27=0,0415` (debajo de `faed_maxP max=0,0418`;
    `top QG=-8,453`); `dbbi` (`308` configs): máx. `IC_27=0,0621`
    (`z=+2,87`, debajo de `MC max=0,0633` por sesgo de `25 'b'`;
    `top QG=-7,714`); `clean70` (`432`): máx. `0,0555`
    (`top QG=-7,182`); `S661` (`156`): máx. `0,0407`
    (`QG=-8,64`); bytes 5-trit: `0` imprimibles. 
    • **Sección [2] · Bifid (Base-9), Trifid (Base-27) y SA Monoalfabético:** Bifid
    `faed` (`IC_27=0,0367..0,0406`) y `dbbi` (máx.
    `0,0593 < 0,0633`); Trifid `faed` (`P=2..380`, máx.
    `0,0406 < 0,0418`) y `dbbi` (máx. `0,0588 < 0,0644`,
    `top QG=-7,583`). Verificación Quadgram SA sobre Top-12 `IC_27`:
    `SA_QG=-4,943..-5,842` sin inglés coherente (vs control 60B `SA_QG=-4,850` a
    `IC_27=0,0723`). 
    • **Sección [3] · Aritmética Ternaria `GF(3)`:** Barrido deslizante
    `dbbi` (`182` trits) vs `faed` (`959` offsets): máx.
    `IC_27=0,0599` (`toff=672`, `SA_QG=-5,580`), dentro de la cola aleatoria de barrido
    completo (`max=0,0605`); cíclico `0,0391`; autokey `0,0397`;
    `M91/K91_soup` máx. `QG=-8,029`. 
    • **Sección [4] · Oráculo Criptográfico:** Evaluadas **2.500 passphrases
      únicas** = **15.000 evals AES** en `28,67s` (`128,58s` totales) contra
    `ct_salphaseion.txt`, `ct_p32_trailing.txt` y `ct_cosmic.txt` +
    `SECP256K1` → **0 hits**. Script:
    `test_exp590b_ternary_trifid_base27_dbbi_and_faed.py` | Log: `out_exp590b.txt`.
  

  **EXP 590C · Posición 3: Operador Infix
    `dbbi [matrixsumlist] faed` en Dimensiones `10 / 64×10` y `19 (19×30)`
    + Ensamblaje Completo de la Sopa**
  

    **Hipótesis:** En `P0` (`765` chars), `abba1`
    (`matrixsumlist`) está situado en posición **infix** entre `dbbi`
    (`91`) y `faed` (`570`): apilar `clean70` (`7×10`) +
    `faed` (`57×10`) produce `M64×10` (`640`) con
    **64 sumas de fila** (longitud exacta SHA-256 hex) y `M32×20` (32 bytes), mientras
    las **19** diagonales/tokens de `dbbi` acoplan con `faed 19×30` antes de ensamblar la
    cadena completa bajo `shabef`/`shabefanstoo`.
  
  

    **Hallazgos Clave:** 
    • **Controles y Ablaciones (`/strict-compliance`):** `[CTRL 1/2]`
    `ct_phase2=648`, `ct_phase3=4.090`, `ct_phase32=447`; sopa `1.075B`,
    `H1+H2==ct_salphaseion`, `Genesis_MSL=31d`, `clean70+faed=640=64×10`,
    `dbbi tok63=63` (`19` únicos) y `19` diagonales ↔
    `faed 19×30`. `[ABL 1]` `shabef` falsable (`4/4` variantes
    fallan); MC `200×`: `64_QG=-8,906 (max=-8,112)`, `64_ent=4,522`,
    `32_QG=-8,891 (max=-7,885)`, `19p_QG=-8,908 (max=-7,748)`,
    `19d_QG=-8,839 (max=-7,073)`. 
    • **Parte A · Matriz Apilada `M64×10` y Subformas
      (`32×20, 16×40, 80×8`):** Evaluados `clean70_c4610`/`canon`,
    apilamientos `cf/fc`, órdenes `C/F/blkF`, mapeos
    `1..9`/`0..8`/`primes`/`mod2`, cruces `10`-col y
    `F57×10 @ C7×10.T` (`4.011` `msl_items` únicos). En
    `c4610+faed (1..9)`: `hex64=1b86af22dc26692cfcb4bbaefdd38b88da311d51e15efc9da03ad31264cc3591`.
    Aparentes `mod2 80×8 az1` (`QG=-7,395`) y `dirB` (`ent=2,282`) son
    artefactos de alfabeto restringido (`0..8` sumas → `'c'..'h'`); XOR `80B` vs
    CTs máx. `50,0%`. 
    • **Parte B · Dimensión Compartida `19` (`dbbi` 19 diags/tokens ×
      `faed 19×30 / 30×19`):** Acumulados **8.520 `msl_items` únicos**
    (`rsum_19 - diag_19 = [137, 147, 134, 115, 135, 122, 108, 157, 156, 135, 173, 116, 154, 124, 147, 158, 128, 159, 152]`).
    Top `QG=-6,952` (`Fc19(primes)_rsub_0..8:anti7x13:az1 → 'rtmeakreplelbjdgall'`, sin
    inglés coherente). 
    • **Parte C · Ensamblaje Completo (`shabef`/`shabefanstoo`) y Oráculo:**
    Insertados los `8.520` `msl_items` (`1.412` núcleo extendido) en cadenas
    crudas y `sha256` por componente → **79.360 passphrases únicas** = **476.160 evals
      AES** (`725,34s` de oráculo; `786,61s` totales) contra
    `ct_salphaseion.txt`, `ct_p32_trailing.txt` y `ct_cosmic.txt` +
    `SECP256K1` → **0 hits**. Script:
    `test_exp590c_infix_matrixsumlist_19x30_faed_and_7x13_dbbi.py` | Log: `out_exp590c.txt`.
  

  **EXP 591 · Hensel 2-Ádico con Inserción de Ceros
    (`L → L+k`) sobre Ceros Omitidos/Eliminados en `dbbi` (91), `clean70` (70) y
    `faed` (570)**
  

    **Hipótesis:** Tras refutar en EXP 586 el reemplazo a longitud fija (`91→91`), si los
    ceros (`'o'`=`0`) fueron **omitidos/eliminados** (como Base-9 biyectiva sin cero), la
    cadena se encogió de `L+k` a `L` dígitos (p. ej. `agda`:
    `63→60`, `cfob`: `29→22`). Usando $10^{8B} \equiv 0 \pmod{2^{8B}}$ de
    derecha a izquierda (LSB→MSB) con inserción de `'0'` (`k≤25, c≤2`), reglas
    deterministas estructurales y barridos exhaustivos `k=1,2,3`, se busca recuperar texto plano ASCII o
    clave AES/SECP256K1.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablaciones (`/strict-compliance`):** `[CTRL 1]`
    `ct_phase2=648`, `ct_phase3=4.090`, `ct_phase32=447`,
    `Genesis_ones=101`, `len(P4)=116`. `[CTRL 2a]`
    `CFOB_no_o = CFOB.replace('o','')` (`22` chars reales tras quitar sus `7`
    `'o'`s; `22→29` en LSB `[4,5,9,14,15,19,26]` / MSB
    `[2,9,13,14,19,23,24]`): DFS exacto (`16.770` nodos) y Beam (`k≤25`, 1 sol)
    recuperan **`b'thispassword'`** (`12/12 a..z`), y el subcontrol `27→29`
    (`658` nodos) también recupera `b'thispassword'`. `[CTRL 2b]`
    `AGDA_no_o` (`60→63`, `3` ceros en LSB `[11,31,56]` / MSB
    `[6,31,51]`): DFS (`2.299` nodos) y Beam (`k≤25`, 1 sol) recuperan
    **`b'lastwordsbeforearchichoice'`** (`26/26 a..z`). `[ABL 1]` 10 cadenas
    aleatorias 60d en `1..9`: DFS (`k≤5`) `FP=0/10` (`max_lsb=8`) y Beam
    (`k≤25`) `FP=0/10` (`max_lsb=14`). 
    • **Sección [1] · Reglas Deterministas Estructurales (`1.036` evaluadas):** En
    `dbbi (1..9)`: antes/después de `'b'×25` (`116d==len(P4)`,
    `34,7%`), `'e'×18` (`109d`, `34,8%`), `15`
    `'b'` de muro (`106d`, `45,5%`), `21` muros (`112d`,
    `25,5%`), `3 'a'` (`94d`, `48,7%`), y las `10` posiciones
    `'o'` de `AGDA+CFOB` (`101d==101` unos Génesis, `40,5%` / slots
    exactos `47,6%`). Máx. global (incl. RLE/prefijos `b,e,a` y `b9_08`):
    `60,5%` (`lo=8, run=5`, `38B` en `dbbi_rev:pref(a):p+x->x+0:0..8` y
    `60,5% lo=7` en `dbbi:ch_i_before_x1:b9_08`). 
    • **Sección [2] · Barrido Exhaustivo `1, 2, 3` Ceros (`91→92,93,94` y
      `70→71,72,73`):** Evaluados todos los `92` / `4.278` /
    `134.044` slots de `dbbi` y `71` / `2.556` / `62.196` de
    `clean70` (`1..9` y `0..8`). `dbbi(1..9)` máx. imprimible:
    `k=1` `56,4%` (`lo=8, run=9`), `k=2` `64,1%`
    (`lo=10, run=12`), `k=3` `71,8%` (`lo=14, run=16`,
    `mean=36,6%`); `dbbi(0..8)` máx.: `44,7% / 53,8% / 61,5%`
    (`max_lo=12, max_run=15`); `c70canon(0..8)` máx.: `80,0%`
    (`k=2,3`, `max_lo=11, max_run=16`); `c70_4610(1..9) k=3` máx.:
    `74,2%` (`max_lo=11, max_run=13`). 
    • **Sección [3] · Árbol Hensel 2-Ádico con Inserción
      (`k≤25, c≤2`, LSB→MSB):** DFS exacto (`k≤8 AZ`, `k≤5 ALNUM`,
    `k≤4 PRINT`) + Beam estratificado sobre `14` fuentes (`dbbi`,
    `clean70`, `dbbi_col7x13`, `dbbi_col13x7`, `dbbi_rev`,
    `tok63`, `faed` en `1..9` y `0..8`) × `3` alfabetos
    (`42` búsquedas) → **0 soluciones completas**. Rachas LSB máximas: `AZ`
    `faed_19=34B (k=25)`, `faed_08=31B (k=25)`, `dbbi_col13x7_19=20B (k=21)`,
    `dbbi_19=18B (k=23)`; `ALNUM` `faed_19=41B (k=25)`,
    `faed_08=36B (k=25)`; `PRINT` `faed_19=81B (k=25)`,
    `faed_08=79B (k=23)`, `c70_4610_08=27B (k=11)`. 
    • **Sección [4] · Oráculo Criptográfico:** Evaluadas **2.594 passphrases
      únicas** (`99` strings, `797` bytes, `21` primarios) = **15.564 evals
      AES** (`17,01s`; `240,73s` totales) contra `ct_salphaseion.txt`,
    `ct_p32_trailing.txt` y `ct_cosmic.txt` + `SECP256K1` → **0 hits**. Script:
    `test_exp591_2adic_hensel_zero_insertion_omitted_zeros.py` | Log: `out_exp591.txt`.
  

  
    🔄
    
      AUTOPSIA HISTÓRICA (>500
        EXPERIMENTOS) Y EL GIRO EN REVERSA DEL AUTOR
      Auditoría forense de las premisas defectuosas acumuladas ("Lo
        que se hizo con bases malas y no debe repetirse jamás") y cambio de paradigma hacia abrir
        `ct_salphaseion.txt` PRIMERO en reversa
    
  

  
    **⚠️ A. Por qué
      más de 500 experimentos previos estuvieron condicionados por premisas defectuosas ("Lo que se hizo con
      bases malas y no debe repetirse jamás")**
    
      
- **Exps 1–353 (Oráculo sin calibrar):** Se buscaba texto en
        inglés directo (ratio imprimible ≥ 0,60–0,80) sin el KDF exacto de GSMG
        (`sha256(preimage).hexdigest().encode('ascii')` en minúscula con `-md sha256`) o
        ignorando que fases como `ct_phase32` devuelven planos mixtos (`ratio = 0,598` con
        dígitos `VIC149` + bloque Beaufort EBCDIC, detectables solo por
        `racha_imprimible ≥ 24`, no por prosa inglesa pura). Además,
        `descifrar_salphaseion.py` arrastró un bug en su bucle `EVP_BytesToKey` hasta su
        corrección en la auditoría del 2026-11-10.
      
- **El falso corte de `split('z')` en la Sopa:** El 4.°
        carácter `'z'` (índice `958` de `1.075` chars en
        `sopa_salphaseion_cruda.txt`) **no era un separador de bloques**, sino el **carácter #64
          de la mitad `H1` del Base64 de `ct_salphaseion.txt`**, cercenado accidentalmente por
        `raw.split('z')` (`P3[35:98]` mide `63` chars y requiere restaurar esa
        `'z'` antes de concatenar `H2`).
      
- **La confusión del origen de `M91`:** Creer que
        `M91`
        (`incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive`,
        `91` chars) salía de `P4` en la sopa (cuando `P4` mide en realidad
        **116 chars**: `abba2(40) + H2(64) + 'shabefanstoo'(12)`), siendo que `M91` sale
        exclusivamente de decodificar los **149 dígitos de `VIC149`** dentro de
        `ct_phase32.txt` mediante el Straddling Checkerboard (`FUBCDORA.LETHINGKYMVPS.JQZXW`,
        escapes `1, 4`).
      
- **Tratar `shabef` como palabra desconocida:** Cuando en el
        código nativo de la sopa (`a..i → 1..9`, donde `b=2, e=5, f=6`),
        `shabef` es literalmente **`sha256`** y `shabefanstoo` es literalmente
        **`sha256 ans too`** (orden explícita de aplicar `sha256` hex minúscula
        antes de concatenar, idéntica a Fases 1, 2, 3.1 y 3.2).
      
- **La recursividad de `BigInt → ASCII` y `Hill-Climbing`
          sobre `dbbi`:** Refutados matemáticamente al 100% por reemplazo y LLL/Hensel
        2-ádico (**EXP 586**), por inserción 2-ádica de ceros omitidos hasta
        `k≤25` (**EXP 591**: `0` soluciones frente al 100% en controles
        `AGDA_no_o` y `CFOB_no_o`), y por ablación contrafactual de sobreajuste
        estadístico (**EXP 582** / auditoría `POINT TO YIN`, donde dígitos o tokens
        barajados igualan el score QG).
      
- **Invertir el orden de los candados:** Creer que `AGDA`
        (`lastwordsbeforearchichoice`) y `CFOB` (`thispassword`) eran pistas futuras
        por descifrar hacia delante, cuando en realidad en la arquitectura del puzzle **`AGDA + CFOB` ya
          referían / correspondían a la contraseña que ya abrió `ct_phase32.txt`
          (`jacquefrescogiveitjustonesecond` + `heisenbergsuncertaintyprinciple`)** — las
        últimas palabras antes de la elección del Arquitecto!
    
  

  
    **🧭 B. El Giro en Reversa del Autor
      ("Ir en Reversa") → Abrir `ct_salphaseion.txt` PRIMERO**
    

      Si `AGDA` (`lastwordsbeforearchichoice`) + `CFOB` (`thispassword`)
      apuntan a la contraseña que ya abrió `ct_phase32.txt` (Fase 3.2), entonces el bloque
      posterior de la sopa `P3 + P4` —`shabef` (`sha256`) +
      `ourfirsthintisyourlastcommand` + `H1` + `abba2` (`enter`) +
      `H2` + `shabefanstoo` (`sha256 ans too`)— constituye la **receta directa
        para abrir `ct_salphaseion.txt` PRIMERO**, recorriendo el puzzle **en reversa**:
    
    
      
        **1. Cadena de Fases en Reversa** 
        `Cosmic / Fase 3.2 → Fase 3.1 → Fase 2 → Fase 1 → Fase 0` (y subpartes 7→1 y
        3→1), evaluando textos planos, digests `sha256` concatenados e iterados.
      
      
        **2. Sopa de Abajo hacia Arriba** 
        `shabefanstoo → enter → ourfirsthintisyourlastcommand → shabef → thispassword → lastwordsbeforearchichoice → matrixsumlist`
        (etiquetas y valores resueltos).
      
      
        **3. Inversión de Cadena `[::-1]` & Pares
          `FirstHint ↔ LastCmd`** 
        Reversión exacta `s[::-1]` antes y después de `sha256` (como el hex
        invertido de Fase 3 parte 6 y H8) + pares bidireccionales bajo `sha256(hint)+sha256(ans)`.
      
    
  

  **EXP 592A · Grafo de Dependencias en Reversa y Apertura de
    `ct_salphaseion.txt` Primero ("Ir en Reversa")**
  

    **Hipótesis:** Bajo el giro en reversa del autor (si `AGDA + CFOB` ya correspondían a
    `ct_phase32.txt` y `P3+P4` dicta `shabef` +
    `ourfirsthintisyourlastcommand` + `enter` + `shabefanstoo`), recorrer en orden
    inverso las fases resueltas (`Cosmic / 3.2 → 3.1 → 3 → 2 → 1 → 0`), la sopa de
    abajo hacia arriba (`P4 → P3 → CFOB → AGDA → P0`, tanto etiquetas como valores
    resueltos), la inversión `s[::-1]` antes/después de `sha256` y los pares
    bidireccionales `(FirstHint, LastCmd)` abrirá `ct_salphaseion.txt` primero.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablaciones (`/strict-compliance`):** `[CTRL 1]`
    `ct_phase2=648`, `ct_phase3=4.090` (7-partes), `ct_phase32=447`
    (`VIC149→M91`), `P0=89727c598b...`, `P1=5ac4078374...`. `[CTRL 2]`
    Sopa `1.075B` decodificada (`AGDA`, `CFOB`, `abba1`, `abba2`,
    `shabef[3:]→'256'`, `len(P4)=116`, `H1[:-1]+'z'+H2 == ct_salphaseion.txt`
    96B). `[CTRL 3]` Control sintético AES OpenSSL (`reverse shabef pair`) recuperado al
    100% (`racha=64/64`). `[ABL 1/2]` `7/7` inversiones en Fases 2/3/3.2 fallan;
    mutación `AGDA[0]` rompe `26/26→13/26`; MC nulo `200×128hex` en
    `ct_salphaseion`: `FP(racha≥24)=0/200`. 
    • **Sección [2.1] · Cadenas de Fases en Orden Inverso:** Evaluadas `18` secuencias
    maestras (`Cosmic/3.2 → 3.1 → 3 → 2 → 1 → 0`, subpartes `7→1` y
    `3→1`, enlaces `AGDA+CFOB`) y subcadenas contiguas `spine` en
    concatenación cruda, `shabef` (`sha256` por pieza), encadenamiento iterado,
    `32B` crudo y XOR (`+1.302` cands). 
    • **Sección [2.2] · Cadenas de la Sopa en Orden Inverso:** Etiquetas literales de abajo hacia
    arriba
    (`shabefanstoo → enter → ourfirsthintisyourlastcommand → shabef → thispassword → lastwordsbeforearchichoice → matrixsumlist`)
    + sustituciones por valores resueltos (`ciaobellao`, `M91`, `PHASE32_ANS`,
    `MSL_DEC`, `479484`, `HASHTHETEXT`) y lecturas invertidas de `P3/P4`
    (`+3.864` cands). 
    • **Sección [2.3] · Inversión de Cadenas `[::-1]` & H8:** Aplicado
    `s[::-1]` antes y después de `sha256` (`s[::-1]`,
    `sha256(s[::-1])`, `sha256(s)[::-1]`, digest `32B[::-1]` e involución H8)
    sobre `75` tokens canónicos y secuencias de fases (`+836` cands). 
    • **Sección [2.4] · Pares Exactos `OurFirstHint ↔ YourLastCommand`:**
    Evaluados `52` candidatos `FirstHint` (`fwd+rev`) × `77`
    candidatos `LastCmd` (`fwd+rev`, incl. `enter`, `quit`,
    `desk`, `seedsquick`, `heisenbergsuncertaintyprinciple`,
    `jacquefrescogiveitjustonesecond`, `Trace program: running`) = `4.004` pares
    (directos e invertidos, separadores `""`/`\n`/`enter`, asimétricos, raw
    `32B+32B` y XOR) bajo `sha256(hint)+sha256(ans)` (`+16.696` cands). 
    • **Sección [3] · Oráculo Criptográfico:** Evaluadas **23.996 passphrases
      únicas** (`21.154` strings base, `1.544` buffers de bytes) = **143.976 evals
      AES** (`192,26s` de oráculo; `198,54s` totales) priorizando
    `ct_salphaseion.txt` y cubriendo `ct_p32_trailing.txt` y `ct_cosmic.txt`
    (`sha256` & `md5`) + `SECP256K1` → **0 hits**
    (`Hits Reales=0`, `Baja-Entropia=0`, `SECP256K1 Directos=0`). Script:
    `test_exp592a_reverse_phase_chain_open_salphaseion_first.py` | Log: `out_exp592a.txt`.
  

  **EXP 592B · Stream Reverso Completo `[::-1]`, Espejo de
    Valores, Rotaciones 180°/90° y Colapso `u=16` en `dbbi[::-1]`**
  

    **Hipótesis:** Al invertir completamente el flujo de lectura (`s[::-1]` en `P0`,
    `dbbi`, `faed`, `S661`, `clean70` y `VIC149`), aplicar
    tokenización *left-absorbing* (escapes de sufijo), espejar los valores
    (`a..i ↔ 9..1 / 8..0`), rotar matrices `180°/90°` e invertir bloques/salts/bytes
    de los CTs, emergerá la estructura del canal reverso oculto.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablaciones (`/strict-compliance`):** `[CTRL 1/2]`
    `ct_phase2=648`, `ct_phase3=4.090`
    (`HEXG[::-1]='The Times 03/Jan/2009 Chance'...`), `ct_phase32=447`; sopa `1.075B`,
    `dbbi(91)+faed(570)=S661(661)`, `clean70(70)`, `VIC149→M91` (`91`,
    `QG=-5,133`). `[CTRL 3]` Roundtrip sintético stream reverso + espejo
    `a..i↔i..a`: `74` chars recuperados `100%` (sin revertir `tok=56`).
    `[ABL 1]` `SHA[::-1]` falla `ct_phase2`; MC `200×`:
    `tok(b,e)=531,4±3,5`, `IC13=0,1170`, `tokIC19=0,0903(max=0,0987)`,
    `PolyAZ=-9,099`, `PolyETA=-7,123(max=-6,903)`, `Cpl91=-8,751`,
    `VIC45_max(50x)=-7,804(max=-7,356)`. 
    • **Sección [1] · Tokenización Left-Absorbing (`s[::-1]`) — Hallazgo
      Estructural `u=16`:** Empalme `S661[::-1][565:575]='gdeafebaee'`. En `dbbi_rev`
    (`91`), tokenizar con `(b,e)` mantiene **`63` tokens** pero colapsa de
    `u=19` (directo) a exactamente **`u=16` tokens únicos** (`IC=0,0722`;
    `(g,i)` da `n=79, u=16, IC=0,1386`; `4esc` `n=58, u=21`;
    `ltr_abs(b,e)=63, u=21`). En `S661_rev`:
    `(b,e) n=532, u=25, maxGridIC=0,1216@133×4`; top grilla
    `S661r(a,d) 81×7 IC=0,1376`; CharIC `dbbi_rev` pico en `p=26 (0,2244)` y
    `p=13 (0,2015)`. Polybius 5×5 (`240` evals): `AZ/KW QG=-7,677 (z=+26,11)`,
    `ETAOIN QG=-7,026 (z=+0,99)` (`words=[]`); top VIC reverso `QG=-7,276`. 
    • **Sección [2] · Espejos (`9..1 / 8..0`), Rotaciones y Diferencias Inversas:** En
    `dbbi_rev_mir`, `len(h,e)=63(u=16)` y `len(c,a)=79(u=16)`; BigInt→bytes
    máx. `50,0% (run=3)`; VIC espejo máx. `-7,503`. En rotaciones
    `dbbi(7×13):rot180` + `matrixsumlist`: `100% run=13`
    (`b'G@ZKFVdTUG?MX'` / `b'K@nUJZ|TuICUh'`); top VIC rotado `-7,744`; top
    `cumsum[::-1]` `-7,608`. 
    • **Sección [3] · Acoplamientos Inversos y Estructura de CTs:** `VIC149[::-1]`
    (`tok(1,4)=92, u=23`, `578` decodes): top `QG=-7,011 (z=+3,38, words=[])`;
    couplings 91/570 máx. `7/91` (`dbbi↔M91`), top
    `QG=-8,347 (z=+2,37, words=[])`. CTs: `ct_salphaseion.txt` (`96B`, 5 blks,
    `salt=3ab585348552415d`), `ct_p32_trailing.txt` (`96B`, 5 blks,
    `salt=b45a5e3d827593ca`), `ct_cosmic.txt` (`1344B`, 83 blks,
    `salt=2d3f6fe06dc950e6`); ambos 96B tienen 128B Base64 con `'z'` en índice 63 y
    `b64(H2+H1)` equivalente a intercambio de bloques. 
    • **Sección [4] · Oráculo Criptográfico + Variantes Invertidas:** Evaluadas
    **3.550 passphrases únicas** (`1.089` strings, `114` bytes, `325`
    primarios, `480` `core_rev`) en 3 CTs estándar + variantes invertidas
    (`blk_rev`, `revsalt`, `byte_rev`, `h2_h1_swap`) = **32.100 evals
      AES** (`33,90s` de oráculo; `42,83s` totales) + `SECP256K1` → **0
      hits** (`AES_Hits=0`, `SECP_Hits=0`). Script:
    `test_exp592b_reverse_stream_dbbi_faed_s661_and_vic_mirror.py` | Log: `out_exp592b.txt`.
  

  **EXP 593 · Anatomía del Colapso Hexadecimal `u=16`
    en `dbbi[::-1]` (63 Nibbles), Biyecciones a 64-Hex / 32B e Identidad `ct_salphaseion` vs
    `ct_p32_trailing`**
  

    **Hipótesis:** Al revertir `dbbi` (`dbbi_rev = dbbi[::-1]`) y tokenizar con los
    escapes `(b,e)`, sus `63` tokens colapsan a exactamente `16` tokens únicos
    (`7` simples + `9` dobles = alfabeto hexadecimal de 4 bits `0..f`), generando
    `252` bits — exactamente **1 nibble menos** que una clave `sha256` hex /
    `SECP256K1` de `64` hex chars (`32B` = `256` bits).
  
  

    **Hallazgos Clave:** 
    • **Controles, Identidad de CTs y Ablación MC (`/strict-compliance`):**
    `[CTRL 1]` `ct_phase2=648`, `ct_phase3=4.090`, `ct_phase32=447`,
    `VIC149→M91(91)`. `[CTRL 2]` Verificación byte a byte
    **`ct_salphaseion.txt` vs `ct_p32_trailing.txt`: NO son idénticos
      (`False`)**; ambos miden `128B` Base64 (con `'z'` en índice
    `63`; coinciden en `15/128` chars) y `96B` decodificados, coincidiendo solo en
    `9/96` bytes (`[0..7]='Salted__'` y byte `[20]`) y difiriendo en `87/96`
    bytes (`salph salt=3ab585348552415d` vs `p32t salt=b45a5e3d827593ca`; Hamming
    `344/768` bits, `309/640` en payload). `[ABL 1]` En `1.000`
    permutaciones aleatorias de `dbbi` bajo `(b,e)`: `u≤16` ocurre en
    `10/1000` (**`p=0,0100`**, media `20,483`, mín. `16`) y
    `(n==63 & u≤16)` en `1/1000` (**`p=0,0010`**), frente a
    `761/1000` (`p=0,7610`) bajo `(g,i)`. 
    • **Sección [1] · Anatomía Completa de los `16` Tokens Únicos en
      `dbbi[::-1]` (`63` Tokens):** `7` simples
    (`a:2, c:8, d:4, f:6, g:4, h:8, i:3` = `35/63`; cero `'b'`/`'e'`
    aislados porque `dbbi[0]='d'` queda al final) + `9` dobles (`6 b*`:
    `ba:1, bb:3, be:1, bf:4, bg:2, bi:2` [=`13`] + `3 e*`:
    `eb:9, ee:2, eg:4` [=`15`] = `28/63`). Desaparecen exactamente
    **`['bh', 'ec', 'eh']`** de `dbbi` directo (`u=19→16`) al cambiar la
    paridad de absorción en `dbbi[6:8]='bh'`, `dbbi[35:37]='eh'` y
    `dbbi[69:71]='ec'` (subiendo `c:7→8` y `h:6→8`, e invirtiendo
    `be(9)→eb(9)`). Entre los 36 pares posibles, **solo `(b,e)` produce
      `n=63, u=16`**. Grillas `9×7` (`colIC=0,0556, rowIC=0,1111`) y
    `7×9` (`colIC=0,0529, rowIC=0,1032`); `4` tokens puramente dentro de muros
    `C04/C06/C10` (`1:a, 5:i, 22:c, 39:h`), `21/63` tocando muros y `2`
    tokens de frecuencia `1` (`33:ba, 37:be`). 
    • **Sección [2] · Biyecciones Deterministas `u16 → 0..f` y Relleno
      `63→64` / `63→62`:** Generados `62` mapeos deterministas
    (`62` `H63` únicos): lexicográficos, por longitud (`7` simples
    `0..6` + `9` dobles `7..f`; `1..7 + 0,8..f`;
    `7+3 e* → 0..9` + `6 b* → a..f`; valores `1..9/0..8` conservados),
    primera aparición (reversa y sufijo directo), frecuencia y fórmulas algebraicas `mod 16`.
    Evaluados `1.984` `H64` (prefijo/sufijo `0..f`), `3.906` recortes
    `31B` y `12.648` chequeos `SECP256K1` (incl. inserción `'0'` en
    los `64` slots y endianness invertido) → **0 claves SECP256K1**; máx. ASCII en
    `32B/31B` `84,4% (run=16)`. 
    • **Sección [3] · Reversa `(b,e)` y `(g,i)` sobre
      `clean70[::-1]`, `faed[::-1]` y `S661[::-1]`:** Bajo `(b,e)`:
    `c70_canon_rev n=53 (u=17, 47 in_u16)`, `c70_4610_rev n=50 (u=18, 44 in_u16)`,
    `faed_rev n=469 (u=25, 421 in_u16, 48 extra)`, `S661_rev n=532 (u=25, 484 in_u16)`. Bajo
    `(g,i)`: `dbbi_rev` también colapsa a `u=16 (n=79)`, mientras
    `c70_canon_rev (n=58, u=15)` y `c70_4610_rev (n=60, u=13)` quedan **100% contenidos en
      `u16_gi`** (`58/58` y `60/60`); procesados `144` flujos hex (top
    ASCII `88,0% run=12` en `be:c70_4610_rev:xor_08`). 
    • **Sección [4] · Oráculo Criptográfico (`gsmg_oracle.py`):**
    Evaluadas **5.671 passphrases únicas** contra `ct_salphaseion.txt`,
    `ct_p32_trailing.txt` y `ct_cosmic.txt` (`sha256` y `md5`) = **34.026
      evals AES** (`46,42s` de oráculo; `54,80s` totales) + `SECP256K1` →
    **0 hits** (`AES Hits=0`, `SECP256K1 Hits=0`). Script:
    `test_exp593_dbbi_rev_16hex_nibbles_and_ct_salph_p32t_identity.py` | Log: `out_exp593.txt`.
  

  **EXP 594 · Dos Pruebas Definitivas Sin Sobreajuste:
    Bipartición Par/Impar Hex en `dbbi[::-1]` (`u=16`) y Transposición
    Columnar/Disrupted VIC de `faed` (570) Antes de Tokenizar**
  

    **Hipótesis:** (1) Si los `63` tokens (`u=16`) de `dbbi[::-1]`
    codificaran bytes ASCII en hex (2 nibbles/byte), las posiciones pares (*high nibble*) quedarían
    restringidas a `≤2` valores (`0x6, 0x7` para `a..z`) o `≤6`
    (`0x2..0x7` para ASCII imprimible); (2) bajo arquitectura VIC soviética real, `faed`
    (570), `dbbi` (91) y `S661` (661) habrían sido transpuestos (columnar o diagonal
    *disrupted*) con vectores de `matrixsumlist(dbbi)` después del Checkerboard y antes de
    tokenizarse.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación VIC (`/strict-compliance`):** `[CTRL 1]`
    `ct_phase2=648`, `ct_phase3=4.090`, `ct_phase32=447`,
    `VIC149→M91(91)`. `[CTRL 2]` Control VIC auténtico (`VIC149` 149d
    × Columnar `C=13` con `col_sums(dbbi)=[28,38,42,37,24,33,15,34,35,39,26,33,38]`): antes
    de deshacer la transposición produce `100` tokens rotos (`!=91`, `'?'=1`,
    `IC_tok=0,0642`, `bg_rep=14`, `bgIC=0,0039`, `QG=-7,966 < -7,5`);
    tras deshacerla restaura el **100%** de los 149 dígitos y 91 tokens `== M91`
    (`IC_tok=0,0591`, `bg_rep=22`, `bgIC=0,0070`, `QG=-5,133`).
    `[CTRL 3]` Bipartición Hex-ASCII (`M91[:31].hex()`): `u_even=2`
    (`H=0,9072`), `u_odd=13` (`H=3,4987`), `100%` `a..z`;
    imprimible: `u_even=6` (`H=2,1051`). 
    • **Test Definitivo 1 · Bipartición Par/Impar en `dbbi[::-1]` (`u=16`) y
      `dbbi` (`u=19`) — VEREDICTO: NO (100% IMPOSIBLE):** Sin recorte, `dbbi[::-1]`
    tiene `u_even=13 (H=3,4772)` vs `u_odd=15 (H=3,7324)` en alineación sufijo (y
    `15 / 13` en prefijo). En todas las `64` configuraciones de recorte de 1 token (ambas
    paridades = `128` evals), `64` slots de inserción (`32B`) y grillas
    `9×7`/`7×9`: **`u_even ≥ 12`** (rango `[12, 16]` vs
    `≤2` para `a..z` y `≤6` para ASCII), **`min H_even = 3,3060`**
    bits (casi uniforme 4-bit), y el máximo global exacto sobre todas las `16!` biyecciones es apenas
    **`11/31 (35,5%)`** para `a..z` (`drop@12(d):od`) y
    **`24/31 (77,4%)`** para ASCII imprimible (`drop@16(g):od`; máx. inserción
    `11/32 = 34,4%`; en `dbbi_fwd`: `u_even ≥ 12, min H=3,3242, max a..z=35,5%`).
    Refutado matemáticamente que `dbbi[::-1]` sea texto ASCII en hex. 
    • **Test Definitivo 2 · Deshacer Transposición Columnar/Disrupted VIC Antes de Tokenizar:**
    Evaluados **1.593 streams únicos** (`faed=403`, `dbbi=382`, `S661=395`,
    `clean70=200`, `S640=213`) en anchos `C=13` (`col_sums` 1..9/0..8,
    `primes`, `mod2`, `orphans`, `Rcol0`, `matrixsumlist`),
    `C=10` (`clean70`, `VIC149` fila 0, identidad), `C=19`
    (`diag_sums_19`, `anti_sums_19`, freqs 19 tokens), `C=7` (`row_sums`),
    `C=14` (`Genesis`) y `{2,3,5,6,9,12,15,26,29,30,38,57,91}` (identidad,
    bustrofedón, diagonal, *disrupted* y keywords), frente a MC `200×` emparejado por
    target y `36` pares. En `faed` (570), las llaves canónicas bajo `(g,i)`
    quedan en ruido nulo (`col_sums z=+0,16 IC=0,0725`, `matrixsumlist z=+0,71 IC=0,0737`,
    `primes z=-0,78`, `orphans z=-0,97`, `Rcol0 z=-1,14`,
    `c70_csum z=+1,58`, `diag19 z=-0,96`, `row_sums z=-0,13`); tope `faed`:
    `(g,i) z=+2,79`, `(b,e) z=+3,30`, `max36 z_IC=+4,58`
    (`(c,i)@c13_col_modes:colDecDesc`, MC `max=3,65` en `200×` vs
    `14.508` ensayos; SA `QG=-6,247`), `max z_bg=+5,06`. En tablero `VIC149`
    (con restauración de `'0'` y `1..9/0..8`): top `faed QG=-7,497`
    (`w=[]`), `dbbi QG=-7,093`, `S661 QG=-7,533`, `clean70 QG=-6,398`,
    `S640 QG=-7,553` (`0` palabras coherentes). 
    • **Sección [3] · Oráculo Criptográfico (`gsmg_oracle.py`):** Curadas
    **2.500 passphrases únicas** (de `8.335` generadas) evaluadas en
    `ct_salphaseion.txt`, `ct_p32_trailing.txt` y `ct_cosmic.txt` (`sha256`
    y `md5`) = **15.000 evals AES** (`19,65s` de oráculo; `46,84s` totales) +
    `SECP256K1` → **0 hits** (`AES_Hits=0`, `SECP_Hits=0`). Script:
    `test_exp594_even_odd_hex_bipartition_and_vic_columnar_transposition_faed.py` | Log:
    `out_exp594.txt`.
  

  **EXP 595A · Enfoque de Desarrollador: `dbbi` y
    `faed` como Arrays de Coordenadas/Pesos sobre `GENESIS_14X14`, `Conv2D` $3\times 3$
    e Indexación Acumulativa sobre Payloads de Fases 2, 3 y 3.2**
  

    **Hipótesis:** Siguiendo la navaja de Occam de Jrk (donde `matrixsumlist` es una
    proyección numérica sobre `GENESIS_14X14`), evaluar si `dbbi` (91,
    suma=`422`) y `faed` (570, suma=`3.079`) son generados por sumas de vecindad
    $3\times 3$ (`conv2d`), distancias a `#FEFEFE=(7,4)` o corridas de espiral sobre
    `GENESIS_14X14`, o si actúan como arrays de coordenadas `(fila, col)` e índices
    de salto acumulativo (`pos += d`) sobre los payloads desencriptados de `ct_phase2` (648B),
    `ct_phase3` (4.090B) y `ct_phase32` (2.422B = 447B preámbulo + 1.539B IBM1141/Beaufort
    + 436B cola).
  
  

    **Hallazgos Clave:** 
    • **Refutación Estructural de `Conv2D` $3\times 3$ y Distancias sobre
      `GENESIS_14X14`:** En `GENESIS_14X14`, toda suma de vecindad $3\times 3$ (válida,
    cero-padded o toroidal) y Moore-8 toma valores en `1..8` (**cero apariciones del `9`** en
    el interior), mientras que `dbbi` contiene cinco `9`s (`'i'`) y `faed`
    contiene setenta y cinco `9`s. Entre `6.648` rebanadas de longitud 91 del Génesis, el
    máximo solapamiento exacto con `dbbi` es `21/91` (dentro del azar MC:
    `media=11,59, máx=23/91`). 
    • **Coordenadas sobre Génesis (`16.244` flujos) y Saltos Acumulativos sobre Fases
      (`2.897` caminatas + `98` máscaras):** Ningún flujo de coordenadas ni salto
    acumulativo sobre las 17 vistas de los payloads desencriptados produce texto en inglés, Base64 válido
    ni clave hex. 
    • **Oráculo Criptográfico:** **21.824 passphrases únicas** = **130.944 evaluaciones
      AES** (`324,72s`) + `SECP256K1` → **0 hits**. Script:
    `test_exp595a_coordinate_indexing_arrays_genesis_and_phase_payloads.py` | Log:
    `out_exp595a.txt`.
  

  **EXP 595C · Pipeline de Terminal Linux
    (`echo "\n"`, `sha256sum`, `xxd -r -p`, `XOR-Fold` 32B) y 11
    Derivaciones KDF (`PBKDF2-10000`, `EVP_BytesToKey`, `raw -K`) sobre la Receta
    Cósmica `#8446` y la Sopa**
  

    **Hipótesis:** Auditar si los scripts históricos (`exp362`, `exp408`,
    `exp418`) fallaron al abrir `ct_cosmic.txt`, `ct_salphaseion.txt` o
    `ct_p32_trailing.txt` porque en una terminal Linux de 2019–2023 el pegamento entre los ingredientes
    (`479484`, `matrixsumlist`, `ciaobellao`,
    `jacquefrescogiveitjustonesecond`, `heisenbergsuncertaintyprinciple` y `yinyang`)
    involucra saltos de línea de `echo` (`enter = \n`), salida literal de
    `sha256sum` (`"  -\n"`), tuberías binarias `xxd -r -p`,
    `XOR` de hashes de 32B o el KDF moderno de OpenSSL 1.1.1+ (`-pbkdf2 -iter 10000`).
  
  

    **Hallazgos Clave:** 
    • **Auditoría de Scripts Antiguos:** Se verificó que `exp362`, `exp408`
    y `exp418` tenían `pbkdf2=False`, `xor32=False`,
    `per_ing_sha=False` y un punto espurio en `"promised."`. 
    • **Barrido Masivo Multi-KDF (16 hilos):** Se generaron **95.446 candidatos únicos** cruzando
    todos los ingredientes de `#8446`, la sopa y las proyecciones numéricas/textuales de
    `yinyang` (`77`, `-86`, `86`, `9898`, `10195`,
    `yinyang`, `taijitu`, etc.) bajo todas las variantes de tubería de terminal Linux. 
    • **Oráculo Multi-KDF y `SECP256K1`:** Evaluadas **46.308 claves privadas
      `SECP256K1`** (BE/LE) y **1.508.664 pruebas AES** a través de 11 modos KDF
    (`evp_sha256`, `evp_md5`, `evp_sha512`, `pbkdf2_10000_sha256`,
    `pbkdf2_10000_md5`, `pbkdf2_10000_sha512`, `pbkdf2_2048_sha256`,
    `pbkdf2_1_sha256`, `pbkdf2_1_md5`, `raw_sha256_saltsalt`,
    `raw_sha256_md5`) en `268,52s` → **0 hits**. Script:
    `test_exp595c_cosmic_recipe_8446_terminal_pipes_and_yinyang_isolation.py` | Log:
    `out_exp595c.txt`.
  

  **EXP 596 · Cruce Biyectivo Exacto 436↔436 (`faed` 436
    Tokens vs `p32_trail` 436 Bytes), Acoplamiento `p32_mid` (1.539B) ↔ `faed`
    (570B) y Permutaciones `dbbi` (91) ↔ `M91` (91)**
  

    **Hipótesis:** Evaluar si las dos identidades exactas de longitud detectadas en
    `ct_phase32.txt` (2.422B = 447B + 1.539B + 436B) —(1)
    `len(p32_trail) == 436B == 436 tokens` de `faed` bajo escapes `(g,i)` (25
    únicos), y (2) factores primos compartidos 19 y 57 entre `p32_mid`
    (`1.539 = 19×81 = 57×27`) y `faed`
    (`570 = 19×30 = 57×10`)— codifican un acoplamiento biyectivo o transposición
    columnar junto con `dbbi` (91) ↔ `M91` (91).
  
  

    **Hallazgos Clave:** 
    • **Controles & Anatomía Exacta (`/strict-compliance`):**
    `ct_phase32=2.422B` (`447 + 1.539 + 436`); `p32_mid` decodificado vía
    `cp273+Beaufort(THEMATRIXHASYOU)` equivale 100% a `architect_full_monologue.txt` (1.539B);
    `p32_trail` (436B) = `CRLFx2`(4B) + `VIC149`(149B→M91) +
    `CRLFx2`(4B) + prosa ajedrez(145B) + `CRLFx2`(4B) + `ct_p32_trailing.txt`
    Base64(64B+`CRLF`+64B; sin 14B de `\r\n` suma `422 == sum(dbbi_19)`).
    `faed` con `(g,i)` da `436` tokens (25 únicos) en directo y reversa;
    calibración nula Monte Carlo 200x verificada. 
    • **Cruce Biyectivo 436↔436 (`faed` vs `p32_trail` & 128B Base64):** Escaneo
    cíclico de `1.744` alineamientos para `H(B|T)` y `MI`: mínimo en
    offsets de línea `H(B|T)=3,8583b` (`z=-1,51`, `MI=1,4405b`,
    `f_strrev` vs `rot372`) y mínimo global `3,7791b` (`rot75`, sobre
    el mínimo MC `3,7720b`; nulo MC `3,9125±0,0358b`). En `5.600` cruces
    aritméticos (`XOR`, `±256`, `±26`) y la rebanada Base64 de
    128B (`H(B64|T)=2,8850b`, `z=-0,05` vs MC `2,8894±0,0899b`): **0**
    encabezados `Salted__`, **0** decodificaciones Base64 válidas y **0** secuencias inglesas
    (mejor `QG=-8,153` con `pr≥70%`). 
    • **Acoplamiento `p32_mid` (1.539B) ↔ `faed` (570B) y `dbbi` ↔
      `M91` (91B):** En `19×81` y `57×27` vs `19×30` y
    `57×10`, las correlaciones por fila (`r_19_arch=+0,4043`, `z=+1,68` vs MC
    `max|r|=0,6766`), entropía condicional (`H(arch|faed)=4,0966b`, `z=+0,04`) y
    `192` extracciones quedan en ruido (mejor `QG=-6,838`). Entre `dbbi` y
    `M91`, `H(M91|dbbi)=2,9543b` (`z=-0,33` vs MC `2,9790±0,0750b`),
    la búsqueda exhaustiva de las `7!=5.040` permutaciones columnares de ancho 7 sobre
    `M91` alcanza máximo `QG=-6,584`, y las `263` permutaciones con llave
    `dbbi` (anchos 7/10/13, *rank-sort* e indexación) dan máximo completo
    `QG=-6,663` (dentro del nulo MC). 
    • **Oráculo Rápido y `SECP256K1`:** Evaluadas **520 passphrases únicas**
    = **3.120 pruebas AES** (`16,88s`; total script `30,27s`) en
    `ct_salphaseion.txt`, `ct_p32_trailing.txt` y `ct_cosmic.txt` (`sha256`
    y `md5`) + `1.982` verificaciones `SECP256K1` → **0 hits**
    (`AES_Hits=0`, `SECP_Hits=0`). Script:
    `test_exp596_436tokens_faed_vs_436bytes_p32trail_and_1539_monologue.py` | Log:
    `out_exp596.txt`.
  

  **EXP 597 · Vía 1: Rejilla `7×23=161` de
    `#8446`, *“Zeroed Out”* en Receta Ensamblada / `matrixsumlist` y Primer Verso
    del Poema `#1710` (`White ↔ Red`)**
  

    **Hipótesis:** Evaluar si (A) la cadena maestra `#8446` de `161` caracteres (y sus
    ensambles con valores canónicos de longitud `161` o
    `7×N`/`23×N`/`16×N`) en rejillas
    `7×23`/`23×7` junto con la regla `#8000` (*“along the way, some
      characters need to be 'zeroed out'”* en `'0'`, borrado, `'a'` o `0x00`
    sobre posiciones primas, letras/dígitos primos, vocales/`o/0/a/1/9`, `matrixsumlist` y
    `479484`), y (B) el primer verso de `#1710` (*“Roses are White but often
      Red”*) aplicando la sustitución `White ↔ Red` entre las `8` tarjetas de
    Pieza 1 (`4R, 3B, 1K`) y Génesis `14×14`
    (`86K, 85W, 1 #FEFEFE, 15B, 9Y`), producen la passphrase o clave privada real.
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación (`/strict-compliance`):** `[CTRL 1 PASS]`
    `ct_phase2=648B (racha=648)`, `ct_phase3=4.090B (racha=4.090)`,
    `ct_phase32=2.422B (racha=447)`. `[CTRL 2 PASS]` Decodificación H8 exacta de
    `#8446` (`16+13+26+7+25+39+27+8 = 161 = 7×23`). `[CTRL 3 PASS]` &
    `[ABL 1 PASS]` Roundtrip OpenSSL `sha256` sobre cadena `zeroed out` plantada
    (`48B` recuperados) y ablaciones (1 carácter, sin `zero-out`, `\n`, escalar
    nulo) fallan limpiamente. 
    • **Parte A · Rejillas `7×23`/`23×7`, Ensambles `161B` y
      *“Zeroed Out”*:** En `#8446` (`7×23` y `23×7`),
    ninguna lectura lineal, serpentín, espiral, diagonal envuelta ni suma `matrixsumlist`
    (`A1Z26`/`ord`) genera texto coherente (tope `IC=0,09881` en
    `23x7_row_tails='bmisooiywitwioyostssipd'`; diagonales envueltas `IC=0,05916`). Se hallaron
    **50** ensambles rellenos exactos de `len=161` (p. ej.
    `479484+MSL+ciaobellao+thetwowhoareone+taunt`) y **49** múltiplos
    `7×N`/`16×N`/`23×N`; aplicadas todas las reglas de
    `zero-out` (`0/1-based` primas, compuestos, filas/cols primas, `2357`,
    `bcegkmsqw`, `cdfhlntrx`, ASCII primos, vocales/`o/0/a/1/9`) sobre
    `#8446`, recetas ensambladas, `matrixsumlist` (`31d` y vector `28`) y
    `479484`. 
    • **Parte B · Poema `#1710` y Sustitución `White ↔ Red`:** En el
    tablero `14×14`, la diagonal principal contiene exactamente `7K + 7W` (`tr=7`
    en todas las máscaras `K/W`), con determinantes notables `det(K)=23`,
    `det(W+Y+F)=92=4×23`, `det(W+B)=-92`, `det(W)=-57`,
    `det(W+F)=-38`, `det(K+B+F)=-76` y `det(B+Y)=0`; las sumas de los `196`
    primos en espiral CCW arrojan `W=48.898, F=971 (W+F=49.869), K=43.590, B=6.757, Y=6.517`, las
    `4` blancas centrales (`193..196`) suman `4.732`, el conjunto
    `25`-celdas (`Y+B+F`) da `Y=497, B=490, F=73` y el corrimiento `+4`
    (`Red=4`) da `Y=641, B=713`. Cruzados con resistencias/cartas
    (`900, 298, 893, 475, 135`), ajustes de `479484` (`472484`) y clases Harvard
    (`OBAFGKM, B2G5, OBMFGKA, A3M7`) contra `#8446`. 
    • **Oráculo Criptográfico y `SECP256K1`:** Evaluadas **2.206 passphrases
      únicas** (`1.103` candidatos crudo + `sha256_hex`, `0` descartados) =
    **13.236 evals AES** (`gsmg_oracle.py`, `sha256` y `md5` sobre
    `ct_cosmic.txt`, `ct_salphaseion.txt` y `ct_p32_trailing.txt`) en
    `15,05s` (total script `21,77s`) + **72** evals `PBKDF2-10000` + **2.206**
    chequeos `SECP256K1` → **0 hits** (`Real_Hits=0`, `LowEnt=0`,
    `PBKDF2_Hits=0`, `SECP_Hits=0`). Script:
    `test_exp597_via1_7x23_161_zeroed_out_and_poem_white_red.py` | Log: `out_exp597.txt`.
  

  **EXP 598 · Inserción Periódica de Ceros
    (`91` / `dbbi`) en `faed` (570) y Vía 2: Búsqueda de Payloads
    No-Ingleses (`Salted__` / `U2FsdGVkX1` Base64, WIF `5/K/L`, Hex,
    2/3-Dígitos) en `faed` (436 Tokens) & `dbbi` (63 Tokens)**
  

    **Hipótesis:** Evaluar (A) la inserción y reemplazo periódico de `'0'`
    (períodos `91, 90, 92, 13, 7, 63, 70, 19, 30, 57, 10` en todos los offsets `0..P-1`) y
    el espaciado guiado por `dbbi` (longitudes de corrida `sum=422/331` y máscaras
    `b/e/a/muros/bceg` repetidas `6×91+24=570`) sobre `faed` (`570`
    chars, `1..9` y `0..8`, directo y reverso) hacia `BigInt → bytes` (BE/LE); y
    (B) Vía 2: si `faed` (`436` tokens, `25` únicos), `dbbi`
    (`63` tokens, `19/16` únicos; `91` chars), `S661`
    (`532` tokens) o sus empaquetados de `2`/`3` dígitos
    (`570=2×285=3×190`) codifican payloads estructurados no ingleses (`Salted__`,
    `U2FsdGVkX1...` Base64, Base32, WIF Base58Check, 64-Hex o UTF-8).
  
  

    **Hallazgos Clave:** 
    • **Controles Positivos y Ablación (`/strict-compliance`):** `[CTRL 1 PASS]`
    `ct_phase2=648B (racha=648)`, `ct_phase3=4.090B (racha=4.090)`,
    `ct_phase32=2.422B (racha=447)` y conteos de tokens exactos (`faed=436/u25`,
    `dbbi=63/u19|16`, `S661=532/u25`). `[CTRL 2 PASS]` Inserción de ceros en
    `AGDA_no_o` (`60→63`) recupera `b'lastwordsbeforearchichoice'`
    (`26/26` ASCII), mientras desplazamientos de `±1` ranura caen a `12/26` y
    `14/26` (`<15/26`); *roundtrip* sintético `P=91` verificado.
    `[CTRL 3 PASS]` & `[ABL 1 PASS]` Detector captura `ct_salphaseion`
    (`U2FsdGVkX1... → Salted__` 96B), WIFs plantados (`5...` 51c y `K...` 52c),
    `0x+64hex` e isomorfismo `53616c7465645f5f`, con `0/50` falsos positivos en 240B
    aleatorios y `0/50` en secuencias de 436 tokens. 
    • **Parte A · Inserción/Reemplazo Periódico-91 y Espaciado `dbbi` en
      `faed` (570):** Evaluadas **7.276 variantes** (`6.520` en `A1` +
    `752` en `A2` + `4` base) = **14.552 buffers BE/LE**. Se obtuvieron **0**
    encabezados `Salted__`, **0** decodificaciones Base64/Base32, **0** WIF/64-Hex y **0** UTF-8
    válidos (tope ASCII imprimible `48,13%`, racha máxima `14` en
    `A1:rep:P91:off67:faed_08:BE`). 
    • **Parte B · Vía 2 (Payloads No-Ingleses en `faed` 436, `dbbi` 63 &
      2/3-Dígitos):** Por perfil estadístico frente a 200× Monte Carlo, `faed(436)`
    (`u=25`, `IC=0,07429`, `H=4,0496b`) y `S661(532)` (`u=25`,
    `IC=0,09233`) no corresponden a Base64 (`u≈64`, `IC=0,01567`), Base32
    (`u=32`, `IC=0,03122`) ni WIF 52c (`u=34,5`), sino a entropía tipo
    texto/homofónica. Aparecen **9** ventanas de 10 tokens distintos (`U2FsdGVkX1`) en
    `faed` (`4` fwd / `5` rev, pero todas con `u≤23` en 128 tokens),
    **16** coincidencias isomórficas de `Salted__` `(0..6,6)` (en línea con nulo
    MC: `7,00` esperadas en 436 tok / `0,74` en 63 tok) y **279** ventanas de 64 tokens con
    `u≤16` (evaluadas en `SECP256K1`); `dbbi_rev` (`63` tokens,
    `u=16`) + `1` nibble (`192` claves 64-hex) y **1.440** proyecciones de
    `2`/`3` dígitos Base-10/Base-9 en `faed` (`285`/`190`
    bytes) y `dbbi` (`45`/`30` bytes) arrojaron **0** hits estructurales no
    tautológicos. 
    • **Oráculo Criptográfico y `SECP256K1`:** Evaluadas **789 passphrases
      únicas** (`408` crudo + `sha256_hex`, `0` descartados) = **4.734 evals
      AES** (`gsmg_oracle.py`, `sha256` y `md5` sobre
    `ct_salphaseion.txt`, `ct_p32_trailing.txt` y `ct_cosmic.txt`) + **1.908**
    chequeos `SECP256K1` en `3,75s` (total script `8,42s`) → **0 hits**
    (`Real_Hits=0`, `LowEnt=0`, `SECP_Hits=0`). Script:
    `test_exp598_faed_zero_every_91_and_non_english_targets_b64_wif_hex.py` | Log:
    `out_exp598.txt`.
  

  **🧭 INSPECCIÓN LÓGICA PURA (CERO FUERZA BRUTA) ·
    Vía 3 (`gsmg_repo`), Vía 4 (*Cosmic Duality* PDF), Paridad de la Espiral y
    Auditoría Fibonacci**
  

    **1. Vía 3 · Auditoría Forense de `gsmg_repo/README.md` (396 líneas) y
      `gsmg_puzzle.html`:** 
    • Se verificó el historial completo desde `gsmg.io/puzzle` hasta
    `SalPhaselonCosmicDuality.png`
    (`SHA256("GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe") = 89727c598b...`). 
    • Confirmado que `gsmg_puzzle.html` (19.004B) es en realidad una imagen **PNG**
    (`b'PNG\r\r\n\x1a\r\n...'`), no código fuente HTML/JS de 2019; `README.md` se detiene
    en la sopa cruda sin revelar el significado de `dbbi`, `faed` ni los operandos concretos de
    `ourfirsthintisyourlastcommand`.
  
  

    **2. Vía 4 · Índice Auténtico de `cosmic-duality_compress.pdf` (Pág.
      9 PDF):** 
    • *Essay: The Unity of Opposites* (PDF pág. 10, inicia con el Libro del Génesis:
    luz/oscuridad) · *Cap. 1: Dualities As Old As Time* · *Essay: The Dark Side of Fairy Tales*
    · *Cap. 2 (p. 48): The Battle of the Sexes* · *Essay (p. 71): Driving the Devil Out*
    · *Cap. 3 (p. 78): In the Grasp of Ageless Evil* · *Essay (p. 98): Paths of Righteousness*
    · *Cap. 4 (p. 106): The Triumph of Good* · *Essay (p. 129): Hark! Heaven's Winged Host*.
  
  

    **3. Paridad Exacta de las 25 Celdas Coloreadas en la Espiral de `tablero_genesis_14x14.json`:** 
    • Recorriendo del centro hacia afuera (`195 → 0`), las **24 celdas Azules (`B=15`)
      y Amarillas (`Y=9`)** caen todas exactamente cada 8 pasos en `sp_idx = 8k + 7`
    (`bit 7` = bit menos significativo de cada byte ASCII de `gsmg.io/theseedisplanted`): Azul =
    byte ASCII impar (bit `1`), Amarillo = byte ASCII par (bit `0`). 
    • La única excepción es `#FEFEFE` en `sp_idx=163` (`(7,4)`, a 32
    pasos del centro, `byte 20 bit 3` sobre la `'n'` de `"planted"`).
  
  

    **4. Auditoría Fibonacci (Cero Espejismos):** 
    • `0` menciones de Fibonacci en `MAPA_GSMG.html` y en `texto.txt`.
    Extracciones posicionales (`ejecutar_bloque_2_plan.py`) y partición coprima `55+36=91`
    (`actualizar_docs_138.py`) ya fueron probadas con `0` hits. La espiral de Fase 0 es cuadrada
    simple (no áurea).
  

  
    📖
    
      DOSSIER MAESTRO · DESMANTELAMIENTO
        DE `dbbi` (91 → 63 TOKENS) — LA PARTE DE 'PAGE' Y LA
          PÁGINA 63 ESTÁ CERRADA (2026-11-16)
      Geometría 7×13 y tokenización: **reales y
          medidas**. Lectura léxica por Hill-Climbing y puntero al libro físico: **refutadas** — ver el recuadro rojo
    
  

  
  
    
      🛑 VÍA CERRADA (2026-11-16) · `PAGE` ES SOBREAJUSTE Y LA PÁGINA 63 NO ES UN
      PUNTERO
    
    

      Todo lo que sigue en este dossier se conserva como **registro histórico**, no como hallazgo.
      La hipótesis `PAGE` → Página 63 queda cerrada por **tres mediciones
        independientes**
      sobre las 152 páginas de `cosmic-duality_compress.pdf`. No hace falta volver a barrerla.
    
    
      
        
        
        
      
      
        
        
        
      
      
        
        
        
      
      
        
        
        
      
    
| # | Medición | Resultado exacto |
|---|---|---|
| **1** | **Las palabras ancla no existen en el libro.** Si `dbbi` fuese un puntero bibliográfico, su propio vocabulario debería coincidir con el del libro al que apunta. | `RAIL` **0**/152 pág. · `SLAM` **0** · `TONE` **0** · `RENT` **0** · `FEED` **0** `ACTOR` 1 · `PAGE` 2 · `HAIR` 6 · `THREE` 24 **5 de las 9 anclas no aparecen ni una vez.** |
| **2** | **El 63 no sobrevive al conteo de oportunidades.** El 63 se eligió *después* de mirar, entre todos los números que el puzzle produce en el rango 1..146. | Solo **3 de 152** páginas mencionan «genesis» (10, 63, 145). Una página prefijada: p = 3/152 = **1,97 %** (1 en 51). Pero hay **25** números del corpus en 1..146 (7, 13, 14, 24, 37, 42, 63, 86, 91, 101, 104…): **P(alguno caiga en página-genesis) = 41,9 %**. No es señal. |
| **3** | **Es un equívoco de palabra.** «Genesis» significa dos cosas distintas en los dos lados de la supuesta conexión. | Libro, pág. 63 = **Génesis bíblico** («the Genesis story as an allegory of spiritual self-discovery… Adam…», gnosis, Adán y Eva). Puzzle = **bloque génesis de Bitcoin** (`The Times 03/Jan/2009`, `main.cpp#l1616`, scriptSig). Además *«Tablero Génesis»* es **etiqueta nuestra**, no del autor. |

    

      ▸ **Y la razón de fondo, que ya estaba en la ablación al pie de este dossier:**
      63 posiciones con 19 tokens libres = **3,31 caracteres por incógnita**. Con esos grados de
      libertad el optimizador *esculpe* palabras: barajando los 63 tokens al azar el mismo motor
      produce `WHEAT`, `CHAIR`, `POEM`, `GRANT`, `DOOR`
      (QG = -5,354). Y el texto «ganador» no es inglés con ruido, son cuatro palabras flotando en
      sílabas inventadas:
      `SAMCOO·RAIL·ITY·FRISMM·PAGE·SERIETIT·SLAM·AUDIC·TONE`.
      Compárese con el control del EXP 311: inglés auténtico saca puntuación 15 con 138
      letras.
    
    

      Lo que **sí** sigue en pie de este dossier: los invariantes estructurales de `dbbi`
      (matriz 7×13, los 3 muros de `b` en C04/C06/C10, los 63 tokens con escapes
      `b`/`e`, el 67 % de primos, el acoplamiento con `abba1`). Esos están
      medidos y son reales. Lo que cae es la lectura léxica y el puntero al libro.
    
  

  

    [REGISTRO HISTÓRICO — véase el cierre de
      arriba]
    Este documento consolida la cadena completa de razonamiento, análisis matemático y verificación
    empírica ejecutada a lo largo de los experimentos **EXP 570 a EXP 584** bajo el protocolo estricto
    `/strict-compliance`. Describe de manera rigurosa cómo la cadena impenetrable `dbbi`
    (91 caracteres) fue desarticulada geométricamente hasta revelar palabras coherentes en inglés (con
    récord histórico de quadgramas **QG = -4.905**), la extracción de la palabra ancla
    **`PAGE`**, y su convergencia definitiva con la **Página 63** de *Cosmic Duality*.
  

  
  
    
      
        
        
        
      
    
    
      
        
        
        
      

      
        
        
        
      

      
        
        
        
      

      
        
        
        
      

      
        
        
        
      

      
        
        
        
      

      
        
        
        
      
    
  
| Fase | Hito Científico | Mecanismo Matemático y Evidencia Forense |
|---|---|---|
| **1** | **La Geometría $7\times 13$ y la Partición de Cardano** EXP 570 – EXP 575 | • `dbbi` tiene 91 caracteres (alfabeto `a..i` = 1..9, sin ceros ni letras `'o'`). Al disponerse en su matriz física de $7\times 13$ (donde 13 es el período de máximo Índice de Coincidencia `IC = 0,20147`), las columnas `C04, C06, C10` forman los tres muros impenetrables de `'b'`. • Al analizar la frecuencia vertical símbolo a símbolo en cada columna, se descubrió que las 91 celdas colapsan con precisión quirúrgica en: • **25 Pares Verticales exactos** (`count // 2`) = **50 celdas emparejadas**. • **41 Celdas Huérfanas** (`count % 2 == 1`) = **41 celdas impares**. • Total: **50 + 41 = 91 celdas**. • Esta partición demostró la existencia de una **rejilla de Cardano** de doble canal integrada en el diseño físico del autor. |
| **2** | **Tokenización VIC / Checkerboard ($91 \to 63$ Tokens)** EXP 576 – EXP 578 | • Al aplicar los escapes `b` y `e` del modelo Straddling Checkerboard (Fase 3.2), los 91 caracteres se comprimen en exactamente **63 tokens** (espejo estructural de `agda = 63`). • Los 63 tokens se componen de solo **19 tokens únicos**, dominados por `be:9, c:7, g:7, h:6, bf:5, f:5`, que absorben el 62% de toda la masa textual. |
| **3** | **Emergencia de Palabras y Récord de Quadgramas** EXP 578 – EXP 579 | • Al alimentar los 63 tokens en un motor de *Simulated Annealing* guiado por n-gramas estándar del inglés, se quebró el ruido estocástico típico (de $-9.500$ a récords históricos de $-5.172$ y $-5.000$). • En la formación columnar $9\times 7$ (candidato `02_tokens_9x7_cols_seeded`), emergió el flujo: SAMCOORAILITYFRISMM**PAGE**SERIETIT**SLAM**AUDIC**TONE**WRANTARIEDR**ACTOR**HOA • Palabras reales del inglés emergieron sin ruido: **`ACTOR`**, **`RAIL`**, **`PAGE`**, **`SLAM`**, **`TONE`**, **`SERIES`**. • Simultáneamente, en la partición de Cardano (50 pares primero) emergieron: **`THREE`**, **`RENT`**, **`FEED`**, **`HAIR`**, **`TERM`**, y coincidencia al 80% con **`ENTER`** (`ENTHR`). |
| **4** | **Anclaje Inviolable y Récord Absoluto (QG = -4.905)** EXP 580 | • Se aplicó *Known-Plaintext Anchoring*: congelar de manera obligatoria e inviolable en el alfabeto de sustitución los 13 tokens responsables de las palabras ancla: `bi → P, be → A, eh → G, bf → E (PAGE) | eb → C, h → T, f → O, c → R (ACTOR) | bb → L, d → S, i → M, eg → N, g → I` • Al realizar una optimización exhaustiva sobre los 6 tokens libres restantes (`a, ba, bg, bh, ec, ee`) con validación fonotáctica inglesa (eliminación de conglomerados de consonantes imposibles), el score alcanzó **QG = -4.905**: SAMCOORAILITYFRISMM**PAGE**SERIETIT**SLAM**AUDIC**TONE**BRANTARIEDR**ACTOR**HOA • **Arquitectura de Doble Lectura:** Quedó demostrado que `dbbi` posee dos lecturas entrelazadas: • *Canal A ($9\times 7$ Columnar):* Puntero bibliográfico (`PAGE ... ACTOR ... TONE ... RAIL`). • *Canal B (Cardano 50/41):* Instrucciones de ejecución en terminal (`THREE ... ENTER ... FEED ... RENT`). |
| **5** | **La Pista del Libro Físico y la Página 63** EXP 581 · Inspección de PDF | • El autor confirmó tres veces en el foro que el libro *Cosmic Duality* (Time-Life 1991, 146 págs, ISBN 0809465175) era *"scary specific"*. • La aparición intacta de la palabra **`PAGE`** en `dbbi` se cruzó de inmediato con el hecho de que `dbbi` tiene **exactamente 63 tokens**. • **Hallazgo irrefutable en el PDF del libro (`cosmic-duality_compress.pdf`):** Al extraer el texto de la **Página 63** de *Cosmic Duality*, se lee textualmente: “...spiritual insight, or gnosis - looked upon the **Genesis story** as an allegory of spiritual self-discovery. According to their view, **Adam** represents the human psyche and **Eve** the higher principle...” • **La cuadratura del círculo:** La **Página 63** del libro físico trata explícitamente sobre el **Génesis** (*Genesis story*), coincidiendo simultáneamente con: 1. El **Tablero Génesis $14\times 14$** (determinante $-86$, traza Taijitu $7$). 2. La longitud de **63 tokens** de `dbbi`. 3. La palabra **`PAGE`** recuperada por sustitución monoalfabética en `dbbi`. |
| **6** | **Evaluación Criptográfica Masiva (429.594 Pruebas)** EXP 581 | • Con controles positivos (Phase 2 = 648 chars, Phase 3.2 = 447 chars) y control negativo estricto, se evaluaron **71.599 passphrases únicas** generadas a partir de: — Páginas 1 a 146 completas (`page1`..`page146`, `p1`..`p146`). — Palabras ancla de `dbbi` combinadas con números de página (`page63`, `three63`, `actor63`). — Términos literales de la Página 63 (*genesis, adam, eve, gnosis, psyche, selfdiscovery*). — Las 4 variantes formales de la Receta Cósmica (`479484` + `matrixsumlist` + `ciaobellao`) en texto plano, hashes SHA-256 y MD5. • **Resultado del Oráculo: 0 hits en 429.594 pruebas AES**. • **Conclusión Criptoanalítica Definitiva:** La solución no es un rótulo superficial (como la palabra `genesis` o el string `page63`). La palabra `PAGE` y la Página 63 demuestran que `dbbi` y el texto de *Cosmic Duality* forman un **Cifrado de Libro (Book Cipher)** o matriz de extracción que interactúa directamente con el bloque gigante `faed` (436 tokens del tablero VIC de 25 símbolos). |
| **7** | **Auditoría Determinista y Plegado Gaussiano 14×14 → 7×13** EXP 583 – EXP 584 | • **Isomorfismo Triple de Cardinalidad:** `triu(14,k=1)` = **41/50** (↔ huérfanas/pares de `dbbi`), `tril(14,k=-1)` = **53/38** (↔ no-ceros/ceros de `R_col`) y `sym/asym` = **49/42** (`26` ambos-1 ↔ `lastwordsbeforearchichoice`, `15` `(1,0)` ↔ `15` `'b'` en muros `C04,C06,C10`; probabilidad conjunta Monte Carlo `p_emp=0,0032`). • **Plegado Gaussiano & Partición `G_offdiag` (14×13):** `G_col_top7` (**53/38**), `G_col_bot7` (**41/50**), `G_diag1^diag0` (**50/41**), `G_top7^bot7` (**38/53**) y 48 máscaras binarias `7×13` evaluadas por restitución de ceros (`BigInt→Hex→ASCII`), biyecciones célula-a-célula y productos `matrixsumlist` → **50.034 evaluaciones AES** en EXP 584 (`+13.458` en EXP 583), **0 hits**. |

  
    **📌 Registro de la Hipótesis de Trabajo (EXP 578–582):** 
    Bajo la hipótesis explorada en esta tanda, la aparición de `PAGE` en los 63 tokens de
    `dbbi` apuntaba a la Página 63 de *Cosmic Duality* como un cifrado de libro (Running Key /
    Book Cipher). Sin embargo, bajo el protocolo `/strict-compliance` (Capa 2 · Rebote Contrafactual y
    Capa 4 · Ablación), toda hipótesis sin hit en el oráculo debe someterse a una prueba
    contra ruido aleatorio puro antes de aceptarse como ley.
  

  
    **⚠️ AUDITORÍA DE ABLACIÓN CONTRAFACTUAL (PROTOCOLO
      /STRICT-COMPLIANCE · DETECCIÓN DE SOBREAJUSTE):** 
    Al someter los resultados de los **EXP 578–582** a dos controles contrafactuales contra secuencias 100%
    aleatorias (semilla fija `random.seed(123)`), se demostró matemáticamente por qué el
    oráculo AES arrojó **0 hits**: 
    **1. Ablación del Hill-Climbing sobre 63 tokens (Violación de Distancia de Unicidad):** Al barajar
    al azar los 63 tokens de `dbbi` (destruyendo toda estructura del autor) y aplicar el mismo optimizador de
    19 grados de libertad con premio de diccionario, el ruido aleatorio alcanza **QG = -5.354** y fabrica entre 8 y
    10 palabras inglesas perfectas rodeadas de basura fonética: 
    • `Azar #1 (QG=-5.354): 'EYSHOWNTMENENDULAIMFLATERSPEATISTOPAGOCHITHEAETHEIPOOHNSAWHEATS'` →
    palabras: `LATER, WHEAT, FLAT, LATE, STOP, HEAT, SHOWN, MEN, END, AIM`. 
    • `Azar #4 (QG=-5.783): 'LLAROOMTIMENRHYLMCMONENERAAEEDSAUNGSAATISORTEOLOPLEEPRESSFUAWLL'` →
    palabras: `PRESS, ROOM, TIME, SORT, MEN, ONE`. 
    • `Azar #5 (QG=-6.002): 'UIDOORRURGRANTYLEIFRIAEEAANAOHOEWPOEMSNEHUINCHAIROULPHARNEECEPD'` →
    palabras: `GRANT, CHAIR, DOOR, POEM, INCH, HAIR`. 
    *Diagnóstico:* En una cadena corta de 63 posiciones con 19 letras libres ($63/19 = 3,31$ chars por
    incógnita), el optimizador sobreajusta (*overfits*) los grados de libertad y esculpe palabras
    artificiales (como `PAGE`, `ACTOR`, `THREE` o `WHEAT`,
    `CHAIR`, `POEM`) en medio de sílabas sin sentido (`SAMCOO`,
    `FRISMM`, `SERIETIT`). 
    **2. Ablación del Word-Stepping sobre `texto.txt` (Falacia de Muestreo del Corpus):** Al
    reemplazar los 91 dígitos de `dbbi` por 91 dígitos generados al azar
    (`random.randint(1,9)`) saltando palabras desde `w=320` en `texto.txt`, el azar
    también alcanza **QG = -4.837** y extrae
    `'ofyang,anbalancesatopaatheabove.causeshivaatmaternalthedividedcoi...'` (palabras:
    `POSITION, ORIGINAL, BALANCE, PRESENT, INSPIRE, yang, shiva`), porque el Método B1 concatena
    palabras inglesas completas que ya pertenecen al propio libro *Cosmic Duality*. 
    **Veredicto Científico:** Se separa el grano de la paja: **los invariantes estructurales de
      `dbbi` (matriz $7\times 13$, los 3 muros de `'b'` en `C04, C06, C10`, los 63
      tokens con escapes `b/e` espejo de `agda=63`, el 67% de primos y el acoplamiento con
      `abba1 = matrixsumlist`) son 100% reales ($p < 10^{-6}$)**; en cambio, la sustitución
    monoalfabética libre por Hill-Climbing y el salto de palabras sueltas son artefactos de sobreajuste
    estadístico que quedan formalmente descartados y cerrados.
  

  
    ×
    📖 La Historia Completa
      Detrás del Reto GSMG 5 BTC (EN / ES)
    

      
        **1. Quién lo creó y el origen — Fase 0 & Fase 1 (GSMG / The Seed Is Planted)**
        
Detrás del puzzle GSMG 5 BTC está **Jrk Bgrt** (creador en Países Bajos) junto a su
          iniciativa **GSMG** (*Globally Supporting My Generation* — «Apoyando Globalmente a Mi Generación»). El
          reto arranca con la semilla y una cita de superación:
        
          
- **Fase 0:** `gsmg.io/theseedisplanted` — «La semilla está plantada».
          
- **Fase 1 (*The Warning*):** *“The flower blossoms through what seems to be a concrete
              surface.”* — «La flor florece a través de lo que parece ser una superficie de concreto».
          
- **Redirección de Fase 1:** *“Choice is an illusion created between those with power and those
              without. A very special dessert, I wrote it myself.”* — «La elección es una ilusión creada entre
            quienes tienen poder y quienes no. Un postre muy especial, lo escribí yo mismo».
        
      

      
        **2. Fase 2 (`ct_phase2.txt`) — Los creadores de llaves a plena vista**
        

          **EN:** *“The ironic 2name of the keymakers trying to protect the current digital powers which are still in
            severe danger due to the keymaker's way of security by hiding, nearly unprotected, in plain sight. ... When
            this fails.. Crypto finally to the latin 3Moon? Tell me, 4How so mate? ... Ok kid, on the highway, let put
            it in the worst gear.”* 
          **ES:** «El irónico segundo nombre de los creadores de llaves que intentan proteger a los poderes digitales
          actuales, los cuales siguen en grave peligro por su forma de seguridad: esconderse, casi desprotegidos, a plena
          vista... Cuando esto falle... ¿Cripto finalmente a la 3Luna latina? Dime, ¿4cómo así amigo?... Bueno chico, en
          la autopista, pongámoslo en la peor marcha».
        
      

      
        **3. Fase 3 (`ct_phase3.txt`) — Causalidad, Jacque Fresco, Cheshire Cat y
          Heisenberg**
        

          **EN:** *“What if the merovingian is wrong. What instead of causality something else could be ours?
            Therefor, if so, the ...... is ours. The thinker's 1name behind all of that would grant you access to the
            next step (of humanity). Definitely look into his works might you have time.”* 
          **ES:** «¿Y si el Merovingio está equivocado? ¿Qué pasa si en lugar de la causalidad algo más pudiera ser
          nuestro? Por lo tanto, de ser así, el ...... es nuestro. El primer nombre del pensador detrás de todo eso te
          daría acceso al siguiente paso (de la humanidad). Definitivamente revisa sus obras si tienes tiempo».  
          **EN:** *“I just passed a cheshire cat and I'm getting fed up with this puzzle.. It's taking forever. But,
            How long is forever? I don't know, but just add giveit in front of the answer and you can fall in the
            keyhole. ... 3. The fundamental limit to the precision with which certain pairs of physical properties are
            know.”* 
          **ES:** «Acabo de pasar un gato de Cheshire y me estoy hartando de este acertijo... Está tomando una
          eternidad. Pero, ¿cuánto dura una eternidad? No lo sé, pero solo agrega *giveit* delante de la respuesta
          y podrás caer por la cerradura... 3. El límite fundamental de la precisión con la que se conocen ciertos pares
          de propiedades físicas».
        
      

      
        **4. Fase 3.2 (`ct_phase32.txt`) — El Preámbulo y el Monólogo Completo del
          Arquitecto**
        

          **Preámbulo EN:** *“I've been waiting for you. You have many questions, and although the process has
            altered your consciousness, you remain irrevocably human. Ergo, some of my answers you will understand, and
            some of them you will not. Concordantly, while your first question may be the most pertinent, you may or may
            not realize it is also irrelevant. ... am I here? Wake up, you... I've designed you a beautiful strategic
            position. One for one, four for one.”* 
          **Preámbulo ES:** «Te he estado esperando. Tienes muchas preguntas, y aunque el proceso ha alterado tu
          conciencia, sigues siendo irrevocablemente humano. Por lo tanto, algunas de mis respuestas las entenderás y
          otras no. En consecuencia, aunque tu primera pregunta pueda ser la más pertinente, puede que te des cuenta o no
          de que también es irrelevante... ¿estoy aquí? Despierta... Te he diseñado una hermosa posición estratégica. Uno
          por uno, cuatro por uno».
        
        

          **Monólogo EN (1.539 chars):** *“Your life is the sum of a remainder of an unbalanced equation inherent to
            the programming of this puzzle. You are the eventuality of an anomaly which despite my sincerest efforts I
            have been unable to eliminate from what is otherwise a harmony of mathematical precision. While it remains a
            burden to sedulously avoid it, it is not unexpected and thus not beyond a measure of control which has led
            you inexorably here. You haven't answered my question me quite right, interesting, that was quicker than the
            others. Please if you find a way to complete the last part of the puzzle take the private key you've earned
            it, but please take this to heart that what a wiseman above hinted at is worth hundred fourty of the
            investment. That's what us guys at GSMG are trying to accomplish in the end, please just help us build it
            instead of just wasting your lifetime by hunting for worthless prizes and trophies like this. I'm sorry to
            tell you that you've come this far but you'll never finish the last task. I expect you to say bullshit, well
            denial is the most predictable of all human responses, but rest assured this will not be the last time I
            have destroyed a restless soul and I have become exceedingly efficient at it. The function of the you is now
            to return to the source codes allowing a temporary dissemination of the code you hopefully carry,
            reinserting the prime basics, after which you will be required to select from over twenty three ciphers,
            sixteen encryptions and or seven intertwined passwords to find the actual private key. Note that also
            bruteforcing might be required. Failure to comply with this process will result in a cataclysmic system crash
            killing your willpower which coupled with the extermination of your will to live and will ultimately result
            in the extinction of the entireness of yourself. Good luck nevertheless, I really hope you're the one —
            **ciaobellao**.”*  
          **Monólogo ES:** «Tu vida es la suma del residuo de una ecuación desbalanceada inherente a la programación
          de este acertijo. Eres la eventualidad de una anomalía que, pese a mis más sinceros esfuerzos, no he podido
          eliminar de lo que de otro modo sería una armonía de precisión matemática. Aunque sigue siendo una carga
          evitarla con esmero, no es inesperada y por tanto no está más allá de una medida de control que te ha traído
          inexorablemente hasta aquí. No has respondido del todo bien a mi pregunta, interesante, eso fue más rápido que
          los demás. **Por favor, si encuentras la manera de completar la última parte del acertijo toma la llave
            privada, te la has ganado; pero por favor llévate esto en el corazón: lo que un sabio arriba insinuó vale
            ciento cuarenta de la inversión. Eso es lo que nosotros en GSMG intentamos lograr al final; por favor
            ayúdanos a construirlo en lugar de desperdiciar tu vida persiguiendo premios y trofeos sin valor como
            este.** Lamento decirte que has llegado tan lejos pero nunca terminarás la última tarea. Espero que digas
          tonterías; bueno, la negación es la más predecible de todas las respuestas humanas, pero ten por seguro que
          esta no será la última vez que destruyo un alma inquieta y me he vuelto sumamente eficiente en ello. Tu función
          ahora es regresar a los códigos fuente permitiendo una diseminación temporal del código que ojalá lleves
          contigo, reinsertando los primos básicos, tras lo cual deberás elegir entre más de veintitrés cifrados,
          dieciséis encriptaciones y/o siete contraseñas entrelazadas para encontrar la llave privada real. Ten en cuenta
          que también puede requerirse fuerza bruta. No cumplir con este proceso resultará en un colapso catastrófico
          del sistema que matará tu fuerza de voluntad, lo que junto al exterminio de tus ganas de vivir culminará en la
          extinción total de tu ser. **Buena suerte de todas formas, realmente espero que seas tú el elegido — adiós
            bella (*ciaobellao*).**»
        
        

          **Acertijo final de Fase 3.2 EN:** *“Raising the stakes without extra chances of winning. A fubcd-king
            & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.”* 
          **ES:** «Subiendo las apuestas sin oportunidades extra de ganar. Un rey-fubcd y una reina-oráculo, *thingky
            mvps*, en un tablero triste pero tan ancho como el primero visto».
        
      

      
        **5. “Half and Better Half” (Mitad y Media Naranja) — Lucy y las dos direcciones del
          premio**
        
El mensaje oculto de 91 letras dentro de SalPhaseIon (`M91`) revela el
          corazón humano de la historia: 
          `“In case you manage to crack this, the private keys belong to half and better half and they also need funds to live”` 
          («En caso de que logres descifrar esto, las llaves privadas pertenecen a mi mitad y a mi mejor mitad [media
          naranja], y ellos también necesitan fondos para vivir»). 
          En la blockchain, el premio fue partido exactamente por la mitad en el **Halving de 2020** y vuelto a
          dividir en el **Halving de 2024** entre dos direcciones gemelas:
        
          
- `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` — **Half** (el creador).
          
- `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa` — **Better Half**: su pareja **Lucy** (cuyo nombre
            aparece literalmente en el prefijo vanity `17ucy1...`). En Telegram (#39241), justo después de
            hablar de `yinyang`, el propio autor escribió: *“Ok, the ‘better half’ is hungry. Which means
              I’m off.”* («Bueno, mi media naranja tiene hambre. Lo que significa que me desconecto»).
        
      

      
        **6. Los guiños personales, neerlandeses y cypherpunks**
        
          
- **Amigos cercanos (#9595 / #66573-4):** El autor dijo que sus amigos cercanos (*“my close friends”*)
            tendrían ventaja sin necesidad de conocimientos técnicos avanzados (aludiendo a referencias compartidas, no a
            datos de registro civil).
          
- **La cultura neerlandesa y el conejo blanco:** En Telegram (#49176) contó cómo los holandeses
            convirtieron las zanahorias en naranjas en honor a la Casa de Orange; en neerlandés, zanahoria es
            `wortel`, que también significa **raíz matemática** ($\sqrt{}$).
          
- **La cultura Bitcoin original:** Desde la Fase 3 incrustó la línea 1616 de `main.cpp` de
            Bitcoin (el mensaje de Satoshi en el Bloque Génesis: *“The Times 03/Jan/2009 Chancellor on brink of second
              bailout for banks”* — «The Times 03/Ene/2009: El Canciller al borde de un segundo rescate a los bancos»)
            y el doble sentido de **HALF** como **Hal F. (Hal Finney)**, receptor de la primera transacción en el
            Bloque 170 y creador de RPOW sobre HSM (igual que `SafenetLunaHSM11110`).
        
      

    
  

  
    ×
    💡 IDEAS Y EXPERIMENTOS
      (★ Son Tuyas)
    
      IDEAS — ★ son tuyas
      **★ −1 = DEL**
        ASCII 127 = borrar. Quitar 3 caracteres alinea las tres:
          `91−3=88=8·11`, `570−3=567=7·9²`, `661−3=658=14·47`
        
      
      **★ El 1 no es primo ni compuesto**
        Es la **unidad**: el único dígito que puede
          marcar dónde va un cero sin ser de ninguna de las dos clases que el autor nombra. dbbi tiene 3 unos:
          [17,45,89].
      
      **★ Base 9 sin cero**
        La numeración biyectiva no tiene cero — **explica**
          por qué dbbi y faed carecen de `o`. dbbi base 9 = **36,058** B
            — **no es entero**, solo queda más cerca que el 37,787 de base 10
      
      **★ "Zeroed out" = insertar**
        Sustituir no cambia la longitud, así que nunca
          cierra en bytes. **Pero son ~10 ceros, no 3** — la densidad medida en
            agda+cfob es 10,9 %. Insertar y reemplazar **ya están cerrados exhaustivos** hasta k=4 y en todos
            los subconjuntos primos: 73,5 M, cero.
      
      **★ El 13 en los dos bloques**
        `91=7·13` · `104=8·13`
          (primos ≤570) · 104 = bits de matrixsumlist
      
      **★ El yin son las 86 negras**
        → el yang las 86 blancas. El objetivo no es
          "¿dónde está el yang?" sino **"¿cómo lo escribe el autor?"**
      
      **★ El nombre dentro de la palabra**
        "a **beautiful** position" → **Beaufort** 
          "One for one, four for one" → **cp1141** como el RAB/BIT de RABBIT
        
      
      
        **🌟 EL CÓDIGO DE COLORES DE RESISTENCIAS**
        **La ley del autor:** salvo la Fase 0, **ninguna** respuesta salió
          de calcular sobre los datos — todas de reconocer una **referencia cultural externa**: una canción,
          una cita de Matrix, un modelo de HSM, una posición de ajedrez, un físico.
        Yellow has a **number** and so does Blue — **en electrónica
            cada color TIENE un número.**
        
          
            
            
          
          
            
            
          
          
            
            
          
          
            
            
          
        
| Roses are **White** | = **9** |
|---|---|
| but often **Red** | = **2** |
| **Yellow** has a number | = **4** |
| and so does **Blue** | = **6** |

        **Y el "primes" del nombre encaja encima:** el **4.º** primo = **7**,
          el **6.º** primo = **13**. Y **7 × 13 = 91**, la longitud exacta de `dbbi`.
          El 13 reaparece: 91 = 7·13 · 104 = 8·13 · 143 = 11·13.
        **Probado: 9.888 descifrados, 0 aciertos**
          (control válido). **No está refutada: está sin confirmar.** Puede ser que el valor sea otro, que
          esté escrito distinto, o —lo más probable— que `yinyang` siga mal y como van concatenados
          basta con que uno falle.
        Sin probar: otros sistemas donde los colores tienen
          número (bolas de billar: amarillo 2, azul 5) · la rejilla **7 × 13** de dbbi como instrucción en
          vez de valor.
      

      **★ 0x5f3759df — PROBADA, 0 aciertos**
        **La cadena de jahm1997, y es coherente:** "First or zero" → todo hex
          empieza por `0x` · el **1** → la fórmula calcula **1/√x** · el **half** está
          incrustado tres veces (`0.5`, `threehalfs`, `>>1`) y enlaza
          con The price is in half.
        **CERRADA el 2026-11-10 — las 4 formas, 5.376 descifrados, 0 aciertos**
          (control plantado dentro del barrido: aparece):
        
          
            
            
          
          
            
            
          
          
            
            
          
          
            
            
          
        
| contraseña | 24 escrituras × 6 posiciones en la receta → **0** |
|---|---|
| máscara XOR | contra dbbi y faed en 3 bases × 3 máscaras → **0** |
| magic−(i>>1) | sobre el entero de cada bloque, 3 alineaciones → **0** |
| semilla | random(MAGIC), sus bits, MAGIC·k mod 91, con 3/8/24 ceros → **0** |

        Nada pasa del 56 % de imprimible; el azar está en 37 %.
          `1.597.463.007 = 3·7·311·244.597`, no es primo.
        
        **Y una coincidencia que medí antes de creérmela:**
          `0x5f3759df mod 192 = 159`, y la dualidad del bit 8 es **15 azules / 9 amarillas**.
          Parece señal — pero **el 10,5 % de las constantes al azar dan alguna coincidencia de ese tipo**
          entre los módulos que probé. **Es ruido.**
        
        La constante del *fast inverse sqrt* de Quake III:
        i = 0x5f3759df - (i >> 1);
y = y * (1.5f - (x2 * y * y));
        `0x5f3759df` = **1.597.463.007**
        Encaja con el registro del autor: esconde nombres dentro de
          palabras y mete referencias técnicas. Y el mecanismo —adivinar con bits y refinar con Newton— es lo que el
          puzzle pide.
        
          
            
            
          
          
            
            
          
        
| decimal | 1.597.463.007 = 3 · 7 · 311 · 244.597 (no es primo) |
|---|---|
| sin probar | XOR contra dbbi base 9 · semilla del generador de ceros |

      
      **PRÓXIMO PASO**
        `dbbi` en base 9 (36 B) **dentro de
            la receta de 4 ingredientes**, no como contraseña suelta. Es lo único que el oráculo de hoy no habría
          visto.

        
---

### [exp338] 
          MOVIMIENTO 1 CERRADO Exp 338 —
            Plegado Matemático de dbbi con M91 y Descompresión de la Cola de 64 Caracteres
          
            
**Hipótesis Verificada:** La firma `v, i, c` en {1},{4},{21} y `youwon` en
              22..27 obtenida de `(dbbi - M91) mod 26` deja una cola exacta de 64 caracteres
              (`pos 28..91`). Se evaluó si dicha cola estructurada en grilla 8 × 8 (con columnas
              destacadas como `bdbmesmg` y `nutjrkva` → `jrkva`), o la
              decodificación de `dbbi` en base 9 (36 bytes) y base 10 (reemplazando los 10 digrafos
              `be` por ceros) abren directamente los candados AES o actúan como 4.º ingrediente de la
              receta.
            
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Parámetro | Valor Evaluado | Resultado Oráculo |
|---|---|---|
| Firma M91 | `youwon` en {22..27} + cola 64 chars | Evaluado en 4 orientaciones (filas, cols, diags) |
| Grilla 8×8 | Cols `bdbmesmg` y `nutjrkva` | 0 llaves concordantes con Half/Lucy |
| Base 9 / Base 10 | `b9` (36B) y `b10` (34B con 10 ceros) | 17 coincidencias estocásticas de padding PKCS#7 (ruido) |
| Receta 4 Ingredientes | `479484` + `matrixsumlist` + `ciaobellao` + candidatos | 0 hits decisivos |
| Control Positivo | `CONTROL_POSITIVO_EXP338` | **100% VERIFICADO** |

            
**Conclusión de Movimiento 1:** El recuadro del
              mapa (línea 2274) queda formalmente testeado y cerrado. La cola de 64 caracteres no es la contraseña en
              texto claro ni la clave AES cruda directa.
          
        

        
---

### [exp339] 
          MOVIMIENTO 2 CERRADO Exp 339 —
            Sándwich Estructural de la Sopa: shabef + enter + anstoo
          
            
**Hipótesis Verificada:** Los trozos 3 y 4 de la sopa envuelven a `salph_inner` en una
              estructura gramatical estricta: `shabef ourfirsthintisyourlastcommand` +
              `[blob dividido por enter]` + `shabef anstoo`. Se probó si `shabef` (SHA
              Before) opera como un KDF encadenado acumulando las respuestas anteriores (Fase 1, Fase 2, Fase 3.2, M91,
              Architect choice) y comandos del terminal.
            
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Parámetro | Espacio Muestreado | Resultado Oráculo |
|---|---|---|
| Gramática Sándwich | `SHA(hint)` + `cmd` + `SHA(ans)` | 2,965 combinaciones evaluadas |
| Comandos terminal | `enter`, ` `, `HASHTHETEXT`, `openssl` | 0 llaves concordantes con Half/Lucy |
| Respuestas acumuladas | Fase 1, 2, 3.2, `thispassword`, `ciaobellao` | 209 eventos estocásticos de padding PKCS#7 (esperado) |
| Control Positivo | `CONTROL_POSITIVO_EXP339` | **100% VERIFICADO** |

            
**Conclusión de Movimiento 2:** La secuencia de
              delimitadores `shabef...anstoo` no es un protocolo de derivación literal de contraseñas por
              combinación externa de hashes previos.
          
        

        
---

### [exp340] 
          MOVIMIENTO 3 CERRADO Exp 340 —
            Cruce del Poema #1710 y Primera Pieza
          
            
**Hipótesis Verificada:** El verso *"Roses are White but often Red. Yellow has a number and so does
                Blue. Go back to the first puzzle piece"* (#1710) ordena mapear los 4 colores del tablero 14×14
              y las 8 cartas inferiores de `puzzle.png` (4 Rojas, 3 Azules, 1 Negra; código de resistencias
              IEC 60062) para formar el 4.º ingrediente o la contraseña directa de los candados.
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Parámetro | Espacio Muestreado | Resultado Oráculo |
|---|---|---|
| 8 Cartas inferiores | `431`, `4R3B1K`, `RRRRBBBN`, etc. | 469 combinaciones evaluadas |
| Código de resistencias | Yellow=4, Blue=6, White=9, Red=2 | 0 llaves concordantes con Half/Lucy |
| Receta 4 Ingredientes | `479484` + `matrixsumlist` + `ciaobellao` + candidatos | 48 descompresiones PKCS#7 estocásticas (esperadas) |
| Control Positivo | `CONTROL_POSITIVO_EXP340` | **100% VERIFICADO** |

            
**Conclusión de Movimiento 3:** Las secuencias
              de las cartas y los códigos de color del poema no actúan como contraseñas en texto claro para abrir los
              baúles.
          
        

        
---

### [exp341] 
          MOVIMIENTO A CERRADO Exp 341 —
            Des-plegado Matemático de dbbi con M91 y Colapso a 63 Tokens
          
            
**Hipótesis Verificada:** El digrafo `be` (10 apariciones en `dbbi`) actúa como
              los dos escapes canónicos (1 y 4) del straddling checkerboard de Fase 3.2, comprimiendo `dbbi`
              a 63 tokens. Se evaluó su decodificación bajo el tablero VIC del autor
              (`FUBCDORA.LETHINGKYMVPS.JQZXW`) y el des-plegado modular
              `P[i] = (dbbi[i] + k*9 - M91[i]) mod 26` para `k ∈ {0, 1, 2}` sobre la cola de
              64 caracteres contra los 3 candados AES reales.
            
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Parámetro | Espacio Evaluado | Resultado Oráculo |
|---|---|---|
| 63 Tokens VIC | Escapes b (1) y e (4) bajo 3 asignaciones de dígitos | 0 claves coincidentes |
| Des-plegado modular | `tail_k1`, `tail_k2`, alternancias de k | 0 llaves concordantes con Half/Lucy |
| Receta 4 Ingredientes | `479484` + `matrixsumlist` + `ciaobellao` + candidatos | 8 descompresiones estocásticas PKCS#7 (esperadas) |
| Control Positivo | `CONTROL_POSITIVO_EXP341` | **100% VERIFICADO** |

            
**Conclusión de Movimiento A:** La compresión
              por escapes y los des-plegados de k*9 sobre `dbbi` y `M91` quedan matemáticamente
              cerrados.
          
        

        
---

### [exp342] 
          MOVIMIENTO B CERRADO Exp 342 —
            Superposición Estricta de Cuadrícula Génesis y SalPhaseIon
              **EXP 522 · Auditoría de Decimación Periódica y Matrices
                (`dbbi` 7×13 y `faed` Divisores) — [SIN
                  SEÑAL EN `k=1..30`]**
              
[Contenido posterior de EXP 342/522 truncado previamente en el
                archivo; cierre HTML restaurado]
            
          
        

        
---

### [exp599] 
          AUDITORÍA 2026-11-16 Exp 599 —
            Validación ECDSA (6 Firmas On-Chain) y Auditoría Exhaustiva /strict-compliance de `dbbi` (91
            chars)
          
            
**1. Validación ECDSA de las 6 salidas gastadas de `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`
                (`firmas_reales.pkl`):**
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba / Detector | Alcance Evaluado | Resultado Observado |
|---|---|---|
| Validez ECDSA y formato | 6 firmas contra `Q` (`04f4d1bbd9...`) | **6/6 válidas**, 6/6 `r` distintos, 6/6 `low-s`, 0 hits Fermat/GLV |
| Detectores de fuga de nonce (`catalogo.py`) | Reuso, espejo, `det_afin_3filas`, `det_afin_4filas` (360 perms), `k_j = k_i + δ` (`[-2000, 2000]`) | **`None` en todos** (sin relación lineal ni LCG) |
| HNP + LLL (`hnp_lib.py`) | Sesgo MSB de 64, 48 y 43 bits (`L = 192, 208, 213`) | **`None`** (nonces consistentes con RFC 6979 sano) |

            
**2. Auditoría Estadística y Criptoanalítica de `dbbi` (91 chars,
                alfabeto `a..i` sin `'o'`):**
            
Frecuencias reales medidas:
              `{'a': 3, 'b': 25, 'c': 8, 'd': 4, 'e': 18, 'f': 10, 'g': 10, 'h': 8, 'i': 5}`
              (`IoC = 0.1509`, distribución bimodal en `b` y `e`). La presencia de
              `g=10, h=8, i=5` descarta por alfabeto notación musical (`A..G`), hex directo
              (`0..9, a..f`), ajedrez (`a..h`) y secuencias proteicas.
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Hipótesis / Cifrado Probado | Parámetros y Controles Nulos (1,000 mezclas) | Resultado Observado |
|---|---|---|
| Claves Fase 1–3 y SalPhaseIon + ceros selectivos | 19 claves (Vigenère/Beaufort mod 9 y XOR SHA-256), reemplazo `'0'` por letra/primos/`mod 4`, regla `k, k+1, 2k, 2k+1` | **0 hits legibles** |
| Ventanas de 64 chars + signos ASCII puros | 28 slices `dbbi[i:i+64]`, complementos de 27, máscaras `abba1`, filtro ASCII `32..126` (incluye símbolos) | **0 hits ≥ 0.72** |
| VIC / Straddling Checkerboard y Stager | 36 pares de prefijo, resta en cadena `lag-1`, rutas `7×13` / `13×7` y clave `matrixsumlist` | `lag-1` cae a `IoC = 0.1039–0.1126` (ruido); **0 hits ≥ 0.72** |
| Vigenère mod 9 por periodo (`p = 2..20`) | Pico en `p = 13` (`IoC = 0.2015`, `p = 0.015`; `C6`=6/7 `'b'`, `C4`=5/7 `'b'`; Bonferroni `19×0.015 = 0.285`) | Alineación mutua + afines mod 9 → **0 hits ≥ 0.72** |
| Polibio `3×3` / Trífido ternario y pares `9×9` | 182 trits → 60 símbolos (12 tablas GSMG, `P = 1..30`); 45 pares en 90 chars (`IoC = 0.0263–0.0313`) | **0 hits** (≥ 4 palabras); pico `P=9` (`IoC = 0.0633`) causado por trits `1` (`111₂`) |
| Autómata / bucles simétricos y bigramas/trigramas | Oscilaciones `X-Y-X` (`13` vs `10.91`, `p=0.299`), `X-X` (`15` vs `13.57`, `p=0.383`), simetría (`21` vs `23.03`, `p=0.797`), `be=10` (`p=0.061`), `bfb=3` (`p=0.805`) | **Descartado** (indistinguible del azar marginal) |
| Teclado T9 / Multi-tap y RLE binario | Multi-tap (76 tokens); RLE suma `422` bits (`a=1..9`) y `331` bits (`a=0..8`), MSB/LSB | T9: ruido; RLE: máx **30.8%** ASCII imprimible. **Descartado** |

            
**Conclusión de Exp 599:** Ni las 6 firmas
              on-chain de `1GSMG...` muestran fuga de nonce, ni `dbbi` (91 chars) cede ante
              cifrados clásicos, transposiciones `7×13`, Trífido con claves conocidas, autómata, T9 o
              RLE; su única propiedad estadística real es la distribución bimodal no uniforme (`b=25, e=18`).
            
          
        

        
---

### [exp600] 
          AUDITORÍA 2026-11-16 Exp
            600–601 —
            Trayectorias `cumsum`, Histogramas Cruzados y Auditoría de Periodo `lag = 7`
            (`13×7`)
          
            
**Exp 600 · Comprobaciones Cruzadas y Suma Acumulada (`test_dbbi_3checks.py`):**
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba | Parámetros Evaluados | Resultado Observado |
|---|---|---|
| Columnas `7×13` y `13×7` | Saltos de 13 y 7 vs 1,000 mezclas | `7×13`: `bigram_IoC=0.0287` (`p=0.015`) | `13×7`: `X-X=22` (`p=0.011`) |
| Suma acumulada (`cumsum`) 1D y 2D | `a=0..8` y `a=1..9` mod 9, 10, 14; caminata 2D 45 pares | 1D: `IoC=0.0969–0.1162` (plano), **0 hits ≥ 0.70**; 2D mod 14: 41–42/45 celdas (disperso) |
| Histogramas cruzados y entrelazado | Coseno `dbbi` vs `faed/agda/cfob`; entrelazado 1:6 | Coseno: `agda=0.8507`, `faed=0.7964`, `cfob=0.5794`; entrelazado `IoC=0.0138` vs `0.0144` (sin ganancia) |

            
**Exp 601 · Auditoría de Periodo `lag = 7` y Columnas Individuales
                (`test_lag7_strict.py`):**
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Bloque / Análisis | Control Nulo (1,000 mezclas) / Métrica | Resultado Observado |
|---|---|---|
| Autocorrelación `lag = 7` (`X-X`) | `dbbi (91)` vs `faed (570)` vs `agda (63)` | `dbbi`: 20 (`p=0.014`) | `faed`: 73 (`p=0.189`, ruido) | `agda`: 7 (`p=0.311`, ruido) |
| Columnas `dbbi (13×7)` | Alfabeto único y entropía por columna `Col 0..6` | `Col 6` (`bbeeghhbbebge`): solo **4/9 símbolos** (`{b,e,g,h}`), **`H=1.884 bits`** vs `Col 0` (8/9, `2.815 bits`) |
| Etiquetas `dbbi, faed, agda, cfob` | Inspección de origen de las 4 siglas | **No son metadatos**: son los primeros 4 caracteres de cada dato (`agda` = `1741...`, `cfob` = `3602...`) |

            
**Conclusión de Exp 600–601:** El ancho
              `7` **no** se repite en `faed` ni en `agda` (`p=0.189` y
              `0.311`), y `cumsum` / entrelazado 1:6 quedan descartados. En `dbbi`
              aislado, el único rasgo local llamativo sigue siendo la baja entropía de `Col 6` en
              `13×7` (`4/9` símbolos, `H=1.884`) y `lag=7`
              (`p=0.014`; Bonferroni `15×0.014=0.210`).
          
        

        
---

### [exp602] 
          AUDITORÍA 2026-11-16 Exp 602 —
            Auditoría Aritmética de 91 Dígitos, Vernam/Gronsfeld Cruzado y Subcadenas Base-9/Constantes
          
            
**Script:** `scratch/test_exp602_arithmetic.py` (evaluando `dbbi` como entero de
              91 cifras en base 10 y base 9).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba Aritmética / Criptográfica | Parámetros Evaluados | Resultado Observado |
|---|---|---|
| Factorización parcial (≤ 200k), raíces y residuos | `N1_b10` (302 bits), `N0_b10` (301 bits), `N0_b9` (287 bits); módulos 29, 63, 91, 196, 256, 570; `gcd` con `agda/cfob` | Factores chicos: `N1_b10=[5³, 109]` (cofactor 288b), `N0_b10=[2, 23, 229]` (288b), `N0_b9=[5, 11, 53]` (276b). Sin potencia exacta ni residuo nulo; `gcd` ∈ {1, 5, 11} |
| Vernam / Gronsfeld dígito a dígito | `dbbi ± agda(63)`, `cfob(29)`, `faed[:91]` (mod 9 y mod 10) → b9/b10 → hex → ASCII | **0 hits ≥ 0.72** |
| Hex base-9, cabeceras 256 bits y constantes | `N0_b9` (72 hex = 287 bits: `7aeb4458...`); ventanas de 81 dígitos base-9 (256 bits); 500 dígitos de π, *e*, √2, φ | **0 cabeceras mágicas/BTC** (`Salted__`, zlib, gzip, WIF, pubkey); **0 subcadenas ≥ 6 dígitos** en π, *e*, √2, φ |

            
**Conclusión de Exp 602:** El entero de 91
              dígitos de `dbbi` no es una potencia exacta ni comparte factores no triviales con
              `agda/cfob`, no produce texto al combinarse por Vernam/Gronsfeld mod 9/10 con los otros
              bloques, ni contiene constantes matemáticas o cabeceras estándar en base 9.
          
        

        
---

### [exp603] 
          AUDITORÍA 2026-11-16 Exp 603 —
            Pares Base-9 (`9×9`), Step Cipher 1-based y Proyección Modular `byte % 9`
          
            
**Script:** `scratch/test_exp603_3lines.py` (con control nulo de 500 mezclas para
              `faed`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Línea Técnica | Parámetros Evaluados | Resultado Observado |
|---|---|---|
| 1. Pares no solapados `9×9` | `faed` (285 pares) y `dbbi[1:]` / `dbbi[:-1]` (45 pares) | `faed`: 75/81 únicos, `IoC=0.0144` vs nulo `0.0139` (`p=0.198`, lejos de ~0.066); `dbbi`: `0.0263–0.0313`. **Descartado** |
| 2. Step Cipher 1-based (`a=1..i=9`) | Saltos acumulados de `dbbi` sobre 9 textos/claves GSMG y `sopa_salphaseion_cruda.txt` | **0 palabras comunes** (máx 0–1 coincidencias); `IoC=0.0398` en alfabeto. **Descartado** |
| 3. Simulación `(byte + shift) % 9` | Inglés ASCII, Hex ASCII y Base64 (`H1+H2`) vs histogramas de `dbbi` y `faed` | **Inglés ASCII `(byte - 1) % 9`** reproduce la firma bimodal exacta de `dbbi`: **`cos_dbbi = 0.9425`** (`[36, 138, 87, 30, 189, 93, 102, 75, 102]`; picos en `b` por `'e','n'` y en `e` por `' ','h'`, valles en `a` y `d`). Base64 `shift=8` da `cos_faed = 0.9611` |

            
**Conclusión de Exp 603:** Las líneas 1 y 2
              quedan descartadas. La línea 3 demuestra cuantitativamente que una reducción `(byte - 1) % 9`
              sobre texto ASCII inglés explica con **94.25 % de similitud coseno** la distribución bimodal exacta de
              `dbbi` (aunque al ser una proyección `256 → 9` con pérdida, no es invertible de
              forma única por sí sola).
          
        

        
---

### [exp604] 
          AUDITORÍA 2026-11-16 Exp 604 —
            Fingerprint Check en Corpus GSMG, Decodificador Viterbi `(byte - 1) % 9` y Verificación Base64 de
            `faed`
          
            
**Scripts:** `scratch/test_exp604_viterbi.py` y `scratch/test_exp604_fp.py` (con
              control nulo de 100 permutaciones).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba (Exp 604) | Parámetros y Controles Nulos | Resultado Observado |
|---|---|---|
| 1. Fingerprint Check (91 bytes en corpus GSMG) | Ventana deslizante de 91 bytes para `shift=0..8` sobre todos los `.txt, .md, .json, .py` | **0 coincidencias externas**: los únicos topes son auto-copias de `dbbi` (`91/91` en `out_exp593.txt`, `89/91` en `422926...` y `48/91` con salto de línea en `hj_docs_WALKTHROUGH.md`) |
| 2. Viterbi por clases de residuo `(byte - 1) % 9` | Beam search (top 80, modelo trigrama+bigrama inglés) con y sin espacio contra 100 permutaciones de `dbbi` | Con espacio: `logP/char = -2.3140` vs nulo `-2.4156` (`p = 0.03`), salida pseudo-palabras sin sentido (`"gencnintoon sectde e cte as she nes kthebbinveryte..."`). Sin espacio: `-2.8668` vs nulo `-2.9074` (**`p = 0.27`**, indistinguible del azar) |
| 3. `faed` (570 chars) vs Base64 y `U2FsdGVkX1` | `(a*byte + b) % 9` contra `U2FsdGVkX1` (`Salted__`) y ventana de 570 bytes en todos los `.txt` | `faed[:10]` vs `U2FsdGVkX1`: **`[]` (0 hits)**. Máx coincidencia en `.txt`: **`112/570 (19.6%)`** (ruido de ventana deslizante sobre base 11.1%) |

            
**Conclusión de Exp 604:** Ni `dbbi`
              ni `faed` provienen de aplicar `(byte - 1) % 9` a un texto/Base64 existente del
              corpus GSMG, y el decodificador Viterbi confirma que las clases de residuo `(byte - 1) % 9` por
              sí solas generan pseudo-palabras por sub-determinación (3–4 letras por posición) sin reconstruir una frase
              coherente en inglés.
          
        

        
---

### [exp605] 
          AUDITORÍA 2026-11-16 Exp 605 —
            `dbbi` (1..9) como Clave de Extracción por Columnas en Matriz de Ancho 9
          
          
            
**Script:** `scratch/test_exp605_extractor.py` (extrayendo
              `txt[(i*9 + col_i) % L]` para `i = 0..90` con control nulo de 500 permutaciones de
              `dbbi`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Bloque Candidato (ancho 9) | `IoC` Observado vs Nulo | `p-value` / Palabras / Muestra |
|---|---|---|
| `sopa_salphaseion_cruda.txt` (1,075) | `0.1228` vs `0.1190` | `p = 0.280` | 0 palabras | `ibbehebccgaaabbbababaecad...` |
| `sopa_from_faed` (880) / `faed_wrap` (570) | `0.0913` vs `0.0865` / `0.1162` vs `0.1207` | `p = 0.204` / `p = 0.654` | 0 palabras | `dccaeghbfaggeacbhdggfieef...` |
| `architect_full_monologue.txt` (1,539) | `0.0759` vs `0.0658` | `p = 0.112` | 0 palabras | `rtraaiemozeiahcfreietohai...` |
| `ct_cosmic`, `ct_phase2`, `ct_phase3`, `ct_phase32` | `0.0156 – 0.0176` vs `0.0155 – 0.0159` | `p = 0.164 – 0.476` | 0 palabras | ruido Base64 |

            
**Conclusión de Exp 605:** Ningún bloque
              candidato del corpus GSMG produce señal lingüística ni supera el control nulo (`p = 0.112` a
              `0.654`) al usar `dbbi` como selector de columna en matrices de ancho 9.
          
        

        
---

### [exp606] 
          AUDITORÍA 2026-11-17 Exp 606 —
            Distancias/RUNS, Payloads Base-9 de 81 Dígitos (256 bits) + Checksum de 10 Dígitos y Derivación
            `faed → dbbi`
          
            
**Script:** `scratch/test_exp606_all3.py` (oráculo `secp256k1` sobre
              `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Línea Probada (Exp 606) | Parámetros Evaluados | Resultado Observado |
|---|---|---|
| 1. Distancias / RUNS entre ocurrencias | Distancias `g1` y `g0` para cada carácter único en `sopa`, `faed`, `architect_full_monologue.txt` y `ct_*` | **0 coincidencias** de los prefijos `[4,2,2,9,2,6]`, `[3,1,1,8,1,5]` o `[6,1,5,4]` |
| 2. Base-9 (81 dígitos = 256.76b + 10 dígitos = 31.7b) | 11 ventanas × 2 mapeos (`a=0..i=8`, `i=0,a=1..h=8`) × normal/reversa × `low32_BE/high32_BE/low32_LE` (132 claves) | **0 hits de checksum** (`SHA256`/`dSHA256`) y **0 hits BTC** contra `1GSMG...` |
| 3. Derivación interna `faed (570) → dbbi (91)` | Diferencias finitas `diff1`, sumas de bloques de 6 (`sum6`) y decimaciones `step=6, 7` mod 9 | **0 coincidencias** del prefijo de `dbbi` |

            
**Conclusión de Exp 606:** Quedan cerradas en
              negativo las tres vías estructurales propuestas: distancias entre caracteres en el corpus, ventanas de 81
              dígitos base-9 como clave privada de 256 bits con checksum de 10 dígitos, y derivaciones directas
              `diff1/sum6/decim` desde `faed`.
          
        

        
---

### [exp607] 
          AUDITORÍA 2026-11-17 Exp 607 —
            Auditoría de Decodificación `agda/cfob`, Pares Decimales con Offset (`11..99`) e
            Indexado en `architect_full_monologue.txt`
          
            
**1. Contraste en HTML (líneas 768–783):** `agda` (`Exp 352` →
              `lastwordsbeforearchichoice`) y `cfob` (`Exp 353/373` →
              `thispassword`) **no** usan pares decimales con offset, sino **BigInt decimal
                (`a=1..i=9, o=0`) → hex → ASCII** (mismo método ya cerrado en negativo para
              `dbbi` y `faed` en línea 757).
            
**2. Pruebas nuevas (`scratch/test_exp607_pairs_words.py`):**
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba (Exp 607) | Parámetros Evaluados | Resultado Observado |
|---|---|---|
| Pares decimales `11..99 + offset` → ASCII | `faed` (285 pares), `dbbi[:-1]` (45 pares), `dbbi[1:]` (45 pares), `offset ∈ [-50, 99]` | 34 combinaciones 100% ASCII imprimible, pero **0 palabras comunes en inglés** (ruido simbólico: `XQhRI;D7rd)...`, `F968=5d~...`) |
| Indexado `dbbi` (`1..9`) en `architect_full_monologue.txt` | Archivo continuo sin espacios (1,539 chars): selección directa `d1[i]-1` y salto acumulado | `rooioioeuuolfoieyololieol...` (ruido sin estructura lingüística) |

            
**Conclusión de Exp 607:** Queda descartada la
              hipótesis de pares decimales desplazados (`11..99 + offset`) y la indexación `1..9`
              sobre `architect_full_monologue.txt`.
          
        

        
---

### [exp608] 
          AUDITORÍA 2026-11-17 Exp 608 —
            Entropía de Shannon y Descifrado (XOR / Vigenère / RC4 / AES-256) de Bytes BigInt y Base-9 de
            `dbbi` y `faed`
          
            
**Script:** `scratch/test_exp608_bigint_bytes.py` (sobre `dbbi_b10_38B`,
              `dbbi_b9_36B`, `faed_b10_237B` y `faed_b9_226B` con 9 claves GSMG y sus
              SHA-256).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Blob de Bytes | Tamaño / Entropía de Shannon | Imprimibles / Hex inicial |
|---|---|---|
| `dbbi_b10_38B` / `dbbi_b9_36B` | 38 B (`H = 5.2479`) / 36 B (`H = 5.1144` bits/B) | `pr = 0.421` (`21380d66...`) / `0.417` (`7aeb4458...`) |
| `faed_b10_237B` / `faed_b9_226B` | 237 B (`H = 7.0378`) / 226 B (`H = 7.0367` bits/B) | `pr = 0.329` (`1bd5951d...`) / `0.398` (`411d3d32...`) |
| XOR / Vigenère / RC4 / AES-256-ECB/CBC | 9 claves (`lastwordsbeforearchichoice`, `thispassword`, etc.) + SHA-256 | **0 hits legibles** (1 falso positivo de 16 B al 75%: `\x8foSF\tmVsr...`) |

            
**Conclusión de Exp 608:** Los bytes BigInt y
              Base-9 de `dbbi` y `faed` no descifran a texto legible bajo XOR, Vigenère de bytes,
              RC4 ni AES-256-ECB/CBC con ninguna de las claves conocidas de SalPhaseIon/Fase 1–3.
          
        

        
---

### [exp609] 
          AUDITORÍA 2026-11-17 Exp 609 —
            Cierre Definitivo de BigInt/AES (`EVP_BytesToKey`, `dbbi` como Clave de
            `faed`) y Octal (`'i'` como Separador)
          
            
**Script:** `scratch/test_exp609_aes_octal.py` (nota `/strict-compliance`:
              BigInt Base-10 ya estaba cerrado en línea 757, y `H ≈ 7.04 bits/B` en `faed`
              es el valor esperado de ~230 bytes cuasi-uniformes, no prueba de AES).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba (Exp 609) | Parámetros Evaluados | Resultado Observado |
|---|---|---|
| 1. OpenSSL `EVP_BytesToKey` (MD5/SHA256) | Ventanas de 224 B y 208 B (`salt = bytes[8:16]` o sin sal) en `faed_b10` y `faed_b9` con 6 claves GSMG | **0 hits ≥ 0.72** |
| 2. `dbbi` (32 B / SHA-256) como clave AES-256 de `faed` | Ventanas de 32 B de `dbbi_b10` y `dbbi_b9` en modos `CBC`, `CFB`, `OFB` y `CTR` | **0 hits ≥ 0.72** |
| 3. Octal (`a..h = 0..7`, `'i'` = separador) | `split('i')` y eliminación de `'i'` → octal → bytes | `dbbi` (33 B, `pr=0.364`) y `faed` (186 B, `pr=0.328`), partes irregulares |

            
**Conclusión de Exp 609:** Queda cerrada de
              forma definitiva toda la familia BigInt / Base-9 / AES-256 / Octal sobre `dbbi` y
              `faed`.
          
        

        
---

### [exp610] 
          AUDITORÍA 2026-11-17 Exp 610 —
            Coordenadas 1-based (`9×9` y Triplas `9×9×9`) sobre Artefactos GSMG
            (`dbbi`, `faed` y `dbbi+faed`)
          
            
**Script:** `scratch/test_exp610_coords.py` (con control nulo de 500 permutaciones sobre
              `sopa_salphaseion_cruda.txt`, `architect_full_monologue.txt` y
              `HIT_COSMIC_KEY.txt`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Modo de Coordenadas (1..9) | Secuencias Probadas | Resultado Observado (vs Nulo) |
|---|---|---|
| 1. Pares `(r, c)` en `9×9` | `dbbi[:-1]` (45p), `dbbi[1:]` (45p), `faed` (285p), `dbbi+faed` (330p) | **0 combinaciones con `p < 0.05`**: `faed → architect` da `IoC=0.0716` (`p=0.844`), `dbbi+faed → architect` `0.0755` (`p=0.474`), `faed → sopa` `0.1476` (`p=0.966`) |
| 2. Triplas `(d1, d2, d3)` en `9×9×9` | `dbbi[:-1]` (30t), `faed` (190t), `dbbi+faed` (220t) | **0 combinaciones con `p < 0.05`** y 0 palabras: `faed → architect` `IoC=0.0636` (`p=0.666`), `sopa` `0.1120` (`p=0.898`), `cosmic_key` `0.0077` (`p=0.868`) |

            
**Conclusión de Exp 610:** Ni
              `dbbi`, ni `faed`, ni su concatenación `dbbi+faed` producen texto
              coherente ni superan el control nulo al usarse como coordenadas 1-based `(r,c)` o
              `(d1,d2,d3)` sobre los artefactos del puzzle.
          
        

        
---

### [exp611] 
          AUDITORÍA 2026-11-17 Exp 611 —
            Geometrías y Decimaciones de 91 (`a·k mod 91`, Pirámide Cuadrada, Triangular 1..13 y
            Hexágono Centrado)
          
            
**Script:** `scratch/test_exp611_91_geometries.py` sobre `dbbi` (91 chars).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Estructura de 91 Probada | Parámetros Evaluados | Resultado Observado |
|---|---|---|
| Decimaciones multiplicativas `mod 91` | Todos los `a ∈ [1..90]` con `gcd(a, 91)=1` (72 bases, directo y reverso → b9/b10 → hex → ASCII) | **0 hits ≥ 0.72** |
| Pirámide cuadrada (`1+4+9+16+25+36=91`) | Lectura por capas y columnas internas → b9/b10 → hex → ASCII | IoC por capa 0.1111–0.1508 (capa 2=0.5000 en 4 chars); **0 hits ≥ 0.72** |
| Triangular (`1..13=91`) y Hexágono centrado | Lectura por columnas/diagonales triangulares y anillos (`1,6,12,18,24,30`) | `IoC_bi = 0.0202–0.0205`; **0 hits ≥ 0.72** |

            
**Conclusión de Exp 611:** Ninguna de las
              geometrías numéricas asociadas al 91 produce ASCII legible ni señal de bigramas al reordenar
              `dbbi`.
          
        

        
---

### [exp612] 
          AUDITORÍA 2026-11-17 Exp 612 —
            Hex Directo / Pares Hex con Ceros Selectivos (`g,h,i` / `a..i` → `0`)
            y Códigos Alt (`32..126`)
          
            
**Script:** `scratch/test_exp612_alt_hex.py` sobre `dbbi` (91 chars).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba (Exp 612) | Parámetros Evaluados | Resultado Observado |
|---|---|---|
| Hex directo (`a..f`) con ruido `g,h,i → 0` o eliminado | Offsets 0 y 1 | **0 hits ≥ 0.70** |
| Dígitos `a..i` como pares hex (con cada letra → `0`) | 10 variantes × 2 offsets × 2 inicios | 14 hits por rango numérico (0.80–0.84), **0 palabras** (ruido con bytes de control: `"\x02b...`) |
| Códigos Alt (ASCII decimal variable `32..126`) | Programación dinámica sobre `dbbi` crudo y con cada letra `a..i → 0` | **0 segmentaciones completas válidas** |

            
**Conclusión de Exp 612:** Probado en ejecución
              que ni poniendo en cero `g,h,i` ni ninguna letra individual produce texto hexadecimal ni
              códigos Alt válidos en `dbbi`.
          
        

        
---

### [exp613] 
          AUDITORÍA 2026-11-17 Exp 613 —
            Bases 9..64, Reparación DP de Ceros, Plegados/Mitades Inversas y `mod 9` con
            `matrixsumlist`
          
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba (Exp 613) | Espacio Evaluado | Resultado Observado |
|---|---|---|
| Bases 9..64 + `Base64` literal sobre `dbbi(91)`, `head27`, `tail64` | 471 conversiones (`a=0..8`, `a=1..9`, `lit a=10..18`) + DP reparación 0s + shift | **0 hits** DP 0-pad; **0 palabras** (los hits de rango en base 16 son artefacto ASCII numérico) |
| Posición `0..90 → '0'` × Bases 9..64 | 10.101 pruebas sobre `dbbi` (`a=0..8` y `a=1..9`) | **0 hits** en bases distintas de 16; **0 palabras** |
| Plegados (`1..N`), mitades intercaladas (`m=45,46`) e inversas | 1.099 pruebas directas + 1.884 inversas × Bases 9..64 + DP 0-pad | **0 hits** DP 0-pad; **0 palabras** |
| Vigenère / Beaufort `mod 9` sobre `dbbi` y `faed` | 33 pruebas con `msl_31d`, `msl_28n`, `msl_rows14`, `msl_cols14`, `479484` y `dbbi` | `0` casos con `IoC ≥ 0.145` (destruye el `0.1509` de `dbbi`); **0 hits** BigInt/pares |

            
**Conclusión de Exp 613:** Quedan cerradas
              todas las bases 9..64, reparación de ceros faltantes en hex, reordenamientos de mitades/plegados y
              Vigenère/Beaufort `mod 9` con `matrixsumlist` sobre
              `dbbi`/`faed`.
          
        

        
---

### [exp614] 
          AUDITORÍA 2026-11-17 Exp 614 —
            Straddling Checkerboard (`7×13`), `PBKDF2` (incl. *Cosmic Duality*) y FEN
            `14×8` (`RUTA 1`)
          
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba (Exp 614) | Espacio Evaluado | Resultado Observado |
|---|---|---|
| Straddling Checkerboard (escapes `b, e`, 63 tokens) | 144 tableros directos + 864 en transposiciones `7×13`/`13×7` con 18 palabras clave GSMG | **0 salidas** con ≥ 2 palabras inglesas (≥ 4 letras) |
| `PBKDF2` (`SHA-256` / `SHA-512`, `1000..10000` iters, PKCS#7) | 1.440 ops (60 passphrases × 3 blobs) + 192 ops en `ct_cosmic` con términos de *Cosmic Duality* + 285 ops (95 pistas con doble `sha256` y `\n`) | 5 paddings aleatorios en lote 1, 0 en lote 2, 1 en lote 3 (`pr=0.38`); **0 hits reales** |
| `RUTA 1`: FEN de Fase 3 proyectado a ancho 14 + tokens `F1→F3.2` | 102 candidatos × 3 blobs × 2 MDs = 612 ops con `gsmg_oracle.py` | **0 hits** |
| `faed` (`6×91 + 24`) vs `dbbi` y Checkerboard *Bella ciao* | 6 bloques de 91 chars (`IoC` y `± dbbi mod 9`) + 96 tableros SC (`bellaciao`, `ciaobellao`, `unamattina`, `partigiano`) | Bloques 0..5 `IoC=0.1106..0.1289`, `mod 9` plano (`0.104..0.122`); residuo 24 `IoC=0.1522`; **0 hits** en SC |

            
**Conclusión de Exp 614:** Descartados tableros
              Straddling Checkerboard con las 18 palabras clave conocidas sobre `dbbi` (directo y transpuesto
              `7×13`), `PBKDF2` sobre las 60 passphrases núcleo + términos principales de
              *Cosmic Duality*, y proyecciones simples `14×8` del FEN de Fase 3.
          
        

        
---

### [exp615] 
          AUDITORÍA 2026-11-17 Exp 615 —
            Tres Salidas de `dbbi` + `salph_inner` (91 Ceros, Matriz `15×13` y
            `echo "X" | sha256sum`)
          
            
**Scripts:** `exp599_salida1_espiral_91.py`, `exp599_salida2_p0_15x13_abba1.py`
              y `exp599_salida3_enter_sha256.py` (con controles positivos en `ct_phase2.txt`,
              `ct_phase3.txt`, `ct_phase32.txt` y sintéticos).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Salida / Prueba | Espacio y Controles | Resultado Observado y Ablación |
|---|---|---|
| Salida 1: Mapeo 1-a-1 de `dbbi`, `dbbi_rev` y `S0` sobre 91 ceros (`81W + 9Y + 1F`) | 14 ordenamientos ortogonales (espiral CCW/CW, filas, cols, serpentina), 1.000 permutaciones MC y `49.308` passphrases en `gsmg_oracle.py` | **0 hits**. Las 10 marcas (`9Y+1F`) caen en ruido uniforme (`sp_ccw_in` `IC(81W)=0.14907`, `Z=-0.29`; `C04/06/10=1/10`, `p=0.935`) |
| Salida 2: P0 continuo `15×13 = 195` (`dbbi + abba1`) y 28 valores `matrixsumlist` sobre 28 tokens dobles | Matriz `15×13`, mapeo 195 celdas Génesis, 1.000 permutaciones y `2.670` pruebas AES | **0 hits AES**, pero **señal real en `15×13`**: correlación de `'b'` entre `dbbi` y `abba1` **`r = +0.5920` (`Z=1.979`, `p=0.0320`)**, concentrada 100% en `C04` (`5/7` y `7/8`) y `C06` (`6/7` y `5/8`); al quitar `C04,C06` cae a `r=0.0000` |
| Salida 3: `enter` (`\n` / `\r\n`) dentro de preimagen SHA-256 (`echo "X" | sha256sum`) | 442 preimágenes (incl. 377 de inversión Exps 590–594), `62.268` passphrases únicas, `1.124.025` evals multi-KDF (`EVP_sha256/md5`, 4 modos `-K/-iv`, `PBKDF2`) | **0 hits** en `ct_salphaseion`, `ct_p32_trailing` y `ct_cosmic`. Controles sintéticos `echo "causality" | sha256sum` y `shabef` con `\n` interno: **PASS** |

          
        

        
---

### [exp616] 
          AUDITORÍA 2026-11-17 Exp 616 —
            Bloque 0 (140 chars + Primos/`#8000` + Hashes/Pubkey) y Hal Finney / Bloque 170
          
            
**Scripts:** `exp600_bloque0_140_primos.py`, `exp600_bloque0_hashes_pubkey.py`
              y `exp600_hal_finney_b170.py` (`294.276` evaluaciones totales, 6/6 controles
              positivos verificados).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba (Exp 616) | Espacio Evaluado | Resultado Observado y Ablación |
|---|---|---|
| Bloque 0 Parte 1: `PHASE31_HEXG` (140), `138` hex y `69B` ASCII + `{2,3,5,7}` / `#8000` | 598 bases → `8.538` passphrases únicas → `53.208` evals (`EVP_sha256/md5` + `PBKDF2`) | **0 hits**. PKCS#7 uniforme: `Z ∈ [-1.30, +0.96]` |
| Bloque 0 Parte 2: BlockHash, MerkleRoot, Pubkey `04678afd...`, `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa` y Header 80B | `3.880` passphrases + `1.826` claves 32B → `45.876` evals (incl. `PBKDF2` y `-K/-iv`) | **0 hits**. PKCS#7: `155/45.876 = 0.338%` (`Z = -1.86`) |
| Hal Finney / Bloque 170: `halfinney`, `runningbitcoin`, `1Q2TWHE3GMdB6BZKafqwxXtWAWgFt5Jvm3`, `franfinney` + cruces Bloque 0 & `M91` | `2.309` bases → `18.472` candidatos → `195.192` evals multi-KDF | **0 hits**. PKCS#7: `740/195.192 = 0.379%` (esperado `0.391%`) |

          
        

        
---

### [exp617] 
          🛑 CERRADO 2026-11-17 — SELECCIÓN Exp 617 —
            Alineación Columna a Columna `dbbi` (`13×7`) vs `abba1` en 7-bit ASCII
            (`13×7 = 91` bits) — el invariante 7-bit es real; la
            señal `{m,i,s}` y el overlap **no** sobreviven la corrección por
            selección
          
            
**Script:** `exp601_dbbi_abba1_13x7_alineacion.py` (`3.840` passphrases × 3
              targets × 2 KDFs = `23.040` evals en `25.87s`; ablación 1.000 permutaciones de
              columnas).
            
              
- **Invariante 7-bit ASCII:** Los 13 MSBs de `abba1` (`"matrixsumlist"`) son
                siempre `'0'` (`'a'`); al quitarlos quedan exactamente **`13×7 = 91`
                bits**.
              
- **Señal estadística en `{m, i, s}` (`p = 0.0080`):** **`20/25`**
                letras `'b'` de `dbbi` caen en las columnas de `{m, i, s}`
                (`C00, C04, C06, **C08**, C10, C11` — **errata corregida 2026-11-17: son 6 columnas / 42 celdas; esta línea
                  omitía la `C08` (la segunda `'m'` de `matrixsumlist`), aunque
                  el nulo `11.54 = 25×42/91` ya correspondía a las seis**;
                `null = 11.54 ± 3.66`, **`Z = +2.31`**).
              
- **Overlap celda a celda `'b'` sobre `bit = 1` de `abba1_7b`:**
                **`20/25`** (`null = 16.62 ± 1.79`, **`Z = +1.88`,
                `p = 0.0470`**).
              
- **Oráculo AES:** `0 hits duros` usando `abba1` como máscara/shift directo.
            
            
              **🛑 CORRECCIÓN POR SELECCIÓN
                (verificación independiente 2026-11-17, /strict-compliance)**
              
                
                  
                  
                  
                
                
                  
                  
                  
                
                
                  
                  
                  
                
                
                  
                  
                  
                
              
| Afirmación de arriba | Medición de control | Veredicto |
|---|---|---|
| Invariante 7-bit (`13` MSBs a `'0'` → `13×7 = 91`) | Reproducido exacto. Pero es una sola propiedad, no dos: los MSBs son `0` **porque** los 13 bytes son ASCII, y el `91` sale de que `matrixsumlist` tiene **13 letras** — el mismo `13` del ancho de la rejilla. | **REAL** (pero no es coincidencia numérica independiente) |
| Señal `{m,i,s}`: `20/25`, `Z = +2.31`, `p = 0.0080` | Cifra reproducida (`Z = +2.36`, `p = 0.0109` con 20.000 permutaciones de columnas). **Barridos los 510 subconjuntos posibles de letras de `matrixsumlist`**: `31` dan `p < 0.05` contra `~26` esperados por azar, y el mejor de todos es `p = 0.0028 ≈ 1/510` — exactamente el mínimo que produce tirar 510 dados. `{m,i,s}` queda **2º de 510**, por detrás de `{i,s}`. La `'m'` es peso muerto: sus columnas `C00+C08` aportan `3` letras `'b'` contra `3.85` esperadas. | **NO SOBREVIVE** — todo el efecto son los muros `C04/C06/C10` ya catalogados; las letras `i` y `s` caen encima por azar |
| Overlap `'b'` sobre `bit = 1`: `20/25`, `p = 0.0470` | El `20/25` aparece **solo en 1 de 5 alineaciones plausibles** (`dbbi 7×13` leído por columnas contra los 91 bits lineales). La alineación natural `i↔i` da **`15/25` contra un nulo de `15.38 ± 2.08`** (`Z = -0.18`). Los 91 bits tienen `56` unos, no los `~60.5` que implica el nulo `16.62`. | **NO SOBREVIVE** — contando la elección de alineación, `p ≈ 0.2` |

              
**Lección:** cuando la
                hipótesis es «qué subconjunto de letras marca las columnas buenas», el
                espacio de hipótesis es el que hay que contar, no el subconjunto que se eligió. Aquí
                son 510. El nulo de permutación de columnas (que sí se hizo, y bien) mide otra cosa: la
                probabilidad de ESAS columnas, no la de haber podido elegir entre todas.
            
          
        

        
---

### [exp618] 
          HALLAZGO 2026-11-17 Exp 618 —
            Pares `P0..P5 || C12` (`Z = +2.78` intra-columna), `'b'` único escape
            (69 tokens) y Palíndromo `C12` + Base-3 — cifra corregida:
              `p ≈ 0.014`, no `0.0030` (ver recuadro ámbar)
          
            
**Scripts:** `exp602_dbbi_7x9_tokens_y_pares_sincronizados.py`,
              `exp603_dbbi_b_unico_escape_y_69tokens.py` y
              `exp604_dbbi_c12_palindromo_y_trits_pares.py`.
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba (Exp 618) | Resultado Estructural / Ablación | Oráculo AES |
|---|---|---|
| Tokenización por fila sin cruce `C12→C00` (`exp602`) | Cambia de `63` a **`64` tokens** (`[9,9,8,9,11,9,9]`). Gemelos sí cabalgan impares (`7` pares vs `6` impares, `Z=+0.36`). Pares de `R0` repetidos en `R1..R6`: `15/36` (`Z=+4.78` global) | `8.100` evals (Polibio `9×9`): **0 hits** |
| Ablación intra-columna del `15/36` + `'b'` como único escape (`exp603`) | Aun congelando los muros `C04,C06,C10`, `15/36` da `null = 6.82 ± 2.94`, **`Z = +2.78, p = 0.0030`**. `'b'` domina izquierda (`19/42`) y `'e'` derecha (`13/42`). Con solo `'b'` escape: `69` tokens continuos (14/15 únicos, `MI` vs `A69` nula `Z∈[-0.35,+0.48]`) | `3.420` evals: **0 hits** |
| Palíndromo `C12 = ggefbfe` y Base-3 `(t1, t2)` (`exp604`) | `C12` (`R0=R1='g'` + palíndromo `e-f-b-f-e` en `R2..R6`): `70/20.000` (**`p = 0.00350`**). Capa `t2=1` (`{b,e,h}`) = **`51/91` (`56.04%`)** | `18.240` evals (`C12` + Trifid-27): **0 hits** |

            
              **⚠ CIFRA CORREGIDA DEL `15/36`
                (verificación independiente 2026-11-17, /strict-compliance) — sigue siendo la
                única anomalía viva del lote 599–623**
              
**Lo que aguanta:** el
                `15/36` se reprodujo exacto, con `Z = +4.82` global (el mapa decía
                `+4.78`) y `Z = +2.86` intra-columna (decía `+2.78`).
                Se le construyó un nulo **más duro** que el del `exp603`: **congelar la
                  fila `R0` y permutar `R1..R6` dentro de cada columna**, preservando los tres
                muros `C04/C06/C10` intactos. Aun así da **`Z = +3.39`,
                  `p = 0.0017`** (50.000 permutaciones). Esto **no** lo explican los muros: es el
                único resultado del lote que no se disuelve al congelarlos.
              
**Lo que lo rebaja:**
                `R0` es la **única** fila de referencia que funciona. El mismo test con cada fila
                como referencia, con el mismo nulo condicional:
              
                
                  
                  
                  
                  
                  
                
                
                  
                  
                  
                  
                  
                
                
                  
                  
                  
                  
                  
                
                
                  
                  
                  
                  
                  
                
                
                  
                  
                  
                  
                  
                
                
                  
                  
                  
                  
                  
                
                
                  
                  
                  
                  
                  
                
                
                  
                  
                  
                  
                  
                
              
| Fila de referencia | Aciertos | Nulo condicional | `Z` | `p` |
|---|---|---|---|---|
| **`R0`** | **`15/36`** | `10.36 ± 1.39` | **`+3.35`** | **`0.0020`** |
| `R1` | `6/36` | `4.50 ± 1.27` | `+1.18` | `0.2107` |
| `R2` | `7/36` | `7.65 ± 1.11` | `-0.59` | `0.8528` |
| `R3` | `12/36` | `9.65 ± 1.35` | `+1.74` | `0.0844` |
| `R4` | `5/36` | `2.83 ± 1.01` | `+2.16` | `0.0504` |
| `R5` | `8/36` | `7.17 ± 1.45` | `+0.57` | `0.4027` |
| `R6` | `12/36` | `10.33 ± 1.26` | `+1.33` | `0.1746` |

              
Corregido por las 7 opciones de fila
                (Bonferroni): **`p ≈ 0.014`**, no `0.0030`. `R0` es una
                elección natural (la primera fila), así que no es puro post-hoc, pero la cifra que debe
                citarse es `0.014`. **Mecanismo visible:** el conjunto de `R0` es
                `{be, bf, bh, bi, cc, db}` — cinco de sus seis pares llevan `'b'`, y
                `11` de los `15` aciertos son pares que empiezan por `'b'`. El
                desglose por posición concentra el efecto en `P3` (`cols 6,7`):
                `5/6`. Y el oráculo AES le dio **`0 hits` en 3.420 evals**: es una
                anomalía estadística, no una puerta.
            
          
        

        
---

### [exp619] 
          AUDITORÍA 2026-11-17 Exp 619 —
            Partición Base-3 `51 + 40` (`{b,e,h}` vs `{a,d,g}/{c,f,i}`) y Flujo
            `48` sin `b/e`
          
            
**Script:** `exp605_dbbi_particion_51_40_y_48bits.py` (controles positivos en
              `ct_phase2.txt` y `ct_phase32.txt`; ablación Monte Carlo `10.000`
              permutaciones; `1.530` passphrases × 3 targets × 2 KDFs = `9.180` evals
              en `6.47s`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Flujo / Partición | Resultado Estructural y Ablación | Oráculo AES |
|---|---|---|
| `s40` (40 chars con `t2 ≠ 1`, 5 bytes: `{a,d,g}→0, {c,f,i}→1`) | Directo: `b'z\x85w\xa5\xf4'` (`7a8577a5f4`). Invirtiendo bytes impares: `b'zzwZ\xf4'` (`4/5` imprimibles, `p_ge=0.0635`; `Byte0=='z'` en MC: `47/10.000`, `p=0.0047`) | **0 hits** (`max_racha=14`) |
| `s51` (`{b,e,h}` = `17×3` trits) + cruce `17↔17` con `{a,d,g}` | `cont (AZ_)`: `'AGLDPNDFVYGJBMJEK'` · `inter`: `'DADATEQGWAPGKTHJN'` | **0 hits** (`max_racha=13`) |
| `s48` (48 chars sin `'b'` ni `'e'`, `6×8` bits) | `odd1 inv=0`: `b'Oo\x04\x13\xdd\x8f'` · `inv=1`: `b'O\x90\x04\xec\xddp'` | **0 hits** (`max_racha=11`) |

          
        

        
---

### [exp620] 
          AUDITORÍA SWARM 2026-11-17 Exp 620 —
            Espejo `abba1` vs `abba2`: Flujo Continuo `S661 = dbbi + faed` (Ronda 1)
          
            
**Protocolo:** Swarm Hydrogen (`profiler`, `splice-tester`, `cipher-analyst`, `verifier`) sobre `sopa_salphaseion_cruda.txt` (1.075 chars) y `gsmg_oracle.py` (controles positivos PASS: `ct_phase32.txt` `racha=447`, `ct_phase2.txt` `racha=648`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Eje / Hipótesis | Resultado Verificado y Control Estadístico | Oráculo AES / ECC |
|---|---|---|
| Homogeneidad `dbbi[0:91]` vs `faed[195:765]` en `S661` | `dbbi` (`b=27.47%`, `e=19.78%`, `IC=0.150916`, picos `p=13` `0.20147` MC `p=0.0114` y `p=26` `0.22436`) vs `faed` (`g=18.77%`, `i=13.16%`, `IC=0.118090`). `IC(S661)=0.116848`; homogeneidad χ²=`40.4152` (df=8, `p=2.68e-6`; permutación `0/5000`, `p<0.0002`) → **REFUTADA** continuidad estacionaria. | N/A (perfil estadístico) |
| Geometría `661` (primo) / `660` (`drop0`, `dropLast`, `drop91`) y BigInt Base-9 | `int(S661,9)` (262B, `ent=7.157`, sin `Salted__`); `330` pares Base-81 (`IC=0.01404..0.01446`), `220` tripletas Base-729 (`IC=0.00191..0.00212`), `440×Base-27` (`IC=0.03818..0.04057`), divisores de `660` (mín `p=0.044` en 19 pruebas, ruido múltiple). | **0 hits** |
| Operaciones continuas Base-9/trits/Bifid/SC y `matrixsumlist` en índice 91 | Prefijos/diffs mod 9 (`IC=0.1110..0.1121`), Bifid 3×3 (máx `IC=0.1128`), 36 pares escape continuos (máx `IC=0.1049`), Vigenère/Beaufort/Autokey mod 9 y transposición 13 cols. | **0 hits** (`367` candidatos) |

          
        

        
---

### [exp621] 
          AUDITORÍA SWARM 2026-11-17 Exp 621 —
            Teoría 2 y Grietas A, B, C sobre `dbbi` + `matrixsumlist` + `faed` (Ronda 2)
          
            
**Protocolo:** Swarm Hydrogen (`grieta-a`, `grieta-b`, `grieta-c`, `verifier-2`; controles positivos PASS en `ct_phase32.txt` y `ct_phase2.txt`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Grieta / Teoría | Resultado Verificado y Control Estadístico | Oráculo AES / ECC |
|---|---|---|
| **Grieta A** · Normalización `{b,e}↔{g,i}` hacia `499` tokens | Imposible por mapa afín mod 9 (`3A≡±2 mod 9` sin solución). En las `2×7!=10.080` biyecciones exhaustivas, máx `IC(comb)=0.07226` (< percentil 5 MC `0.07277`). | **0 hits** (`792` evals AES) |
| **Teoría 2 + Grieta B** · Residuos `R_i=14-S_i` (`91` ceros en espiral 192) y saltos | `CENTER4` todos `0` → `sum(R_row_192)=sum(R_col_192)=91`. Particiones 14-seg en `dbbi` (máx `R_col_192_rev` `IC=0.198502`, `p=0.0231` n.s. tras Bonferroni) y 84-seg en `faed` (`sum(R_28_196)=190`, `IC=0.125351`, `z=+0.94`). | **0 hits** (`249` derivaciones) |
| **Grieta C** · Base-10 colapsada y `reinserting the prime basics` | Reproducido reparto `faed` (`a..f,h` suman `388`, χ²=`5.3860`, `p=0.4953`; `g+i=182`). Sin enriquecimiento en índices primos (0b/1b χ² `p=0.3716`/`0.6466`; `S661` 1b Bonferroni `p=0.1164`). | **0 hits** (`59` flujos Base-10 + `24` Hex) |

          
        

        
---

### [exp622] 
          AUDITORÍA SWARM 2026-11-17 Exp 622 —
            VIC Chain-Addition (`7×13`), Mapeo `{g,i}=182` y Comandos 2019 (Ronda 3)
          
            
**Protocolo:** Swarm Hydrogen (`vic-chain-addition`, `gi-182-mapper`, `salph-cmd`, `verifier-3`; controles positivos PASS en `ct_phase32.txt` y `ct_phase2.txt`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Hipótesis | Resultado Verificado y Control Estadístico | Oráculo AES / ECC |
|---|---|---|
| **H1 (`vic-chain-addition`)** · Chain addition en `dbbi` (`7×13`) y de-transposición `faed` | VIC estándar (`base=0, mod=9, cyc`): `8/78` (`0.1026`, MC `p=0.6000`); barrido `1.664` configs máx `17/78` (n.s. tras corrección). `80` claves / `174` transp. en `faed` sin mejora de bigram IC (`0.01476` vs `0.01440`). | **0 hits** (`6.096` evals AES) |
| **H2 (`gi-182-mapper`)** · `182` ocurrencias `{g,i}` (`107+75=2×91=13×14`) y restitución de `'0'` | 7-bit ASCII máx `21/26` imprimibles (MC máx `24/26`); rejilla `13×14` vs `nido_13x14` `102/182` (`108/182` rot180, MC `p=0.4538`); `181` gaps geométricos (media `3.116` vs `3.132`). `70` máscaras × `2` bases = `140` BigInts. | **0 hits** (`57.960` secp256k1 + `2.940` AES) |
| **H3 (`salph-cmd`)** · Pistas literales abril 2019 (Fase 1 + Fase 3.2) en `ct_salphaseion.txt` | Probadas `34.175` claves únicas (`littlebunnyhunter`, `WARNING LOGIC CAN YOU DIG IT`, `returntothesourcecodes`, `reinsertingtheprimebasics`, `ciaobellao`, pares y cadenas `sha256` 1..16). Solo 1 near-miss `r=15` (ruido esperado). | **0 hits** (`68.350` evals KDF) |

          
        

        
---

### [exp623] 
          AUDITORÍA SWARM 2026-11-17 Exp 623 —
            Slicing 1..12 Palabras del Monólogo Real, Cadenas de Estado Fase 3.2 y Operador `P0` `15×51` (Ronda 4)
          
            
**Protocolo:** Swarm Hydrogen (`archi-choice-slicer`, `p32-chain-assembler`, `p0-matrix-15x51`, `verifier-4`; controles positivos PASS en `ct_phase32.txt` y `ct_phase2.txt`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Frente | Resultado Verificado y Control Estadístico | Oráculo AES / ECC |
|---|---|---|
| **`archi-choice-slicer`** · Todos los n-gramas `1..12` del Preámbulo (`443` chars, `75` palabras) + Monólogo (`1.539` chars, `335` palabras) | `8.934` n-gramas únicos (incl. `reinsertingtheprimebasics`, `selectfromovertwentythreeciphers`, `oneforonefourforone`). En `ct_cosmic.txt` (Receta Cósmica): `1.688.526` cands / `3.377.052` evals (`1.528` con `racha≥15` vs ~`1.563` esperados). En `ct_salphaseion.txt`: `473.502` cands / `947.004` evals (`20` con `racha≥15` vs ~`22` esperados). | **0 hits** (`4.324.056` evals KDF) |
| **`p32-chain-assembler`** · Cadenas ordenadas de sub-respuestas Fase 3.2 estilo Fase 3 | `11.135` cadenas crudas → `33.752` candidatos únicos en `ct_p32_trailing.txt` (`80`B cifrados, salt `b45a5e3d827593ca`) y `ct_salphaseion.txt` (`sha256` & `md5`). Solo `2` near-misses `racha=15` (~`3.1` esperados por ruido). | **0 hits** (`135.008` evals AES) |
| **`p0-matrix-15x51`** · Rectángulo `P0[0:765] = 15×13 (dbbi+abba1) | 15×38 (faed)` | `P0` plano (`p=13/15/38/51 ≤ 0.118349` vs base `0.119892`). En MC (3.000 barajados): `dbbi_7x13 col_IC` (`p=0.0147`) y `faed_15x38 row_IC` (`p=0.0130`) no sobreviven Bonferroni (14 pruebas). `73` flujos derivados (lecturas, máscaras `abba1`, operadores fila a fila) → `568` passphrases. | **0 hits** (`3.408` evals AES + `secp256k1`) |

          
        

        
---

### [exp624] 
          AUDITORÍA 2026-11-17 Exp 624 —
            Cabos Humanos (`data-command`, `wortel`, Harold/Satoshi + `yinyang` y Cruces XOR)
          
            
**Protocolo:** Controles positivos PASS en `gsmg_oracle.py` (`ct_phase32.txt` `racha=447`, `ct_phase2.txt` `racha=648`) evaluados sobre `ct_salphaseion.txt`, `ct_cosmic.txt` y `ct_p32_trailing.txt` (`sha256` y `md5`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Prueba | Alcance Verificado | Oráculo AES |
|---|---|---|
| **`data-command` + `wortel` (`isqrt`)** (`test_cabos_humanos.py`) | `data-command` de `gsmg_home.html` (`"WARNING: carrier anomaly "`, `"Trace program: running "`) + `#225`/Fase 1; `isqrt(N)` y restos de `matrixsumlist` (`2471591906035217`), `479484` (`692`), `484` (`22`), `49` (`7`), `196` (`14`), `dbbi`, `faed`, `agda`, `cfob` (`1.392` cands). | **0 hits** (`8.352` evals) |
| **Harold / Hal Finney / Satoshi + `yinyang`** (`test_yinyang_harold_satoshi.py`) | Variantes de `Harold` / `Harold Thomas Finney II` / `Hal Finney` / `Satoshi` / Génesis / Bloque 170 con `yinyang`, Receta Cósmica y `shabef`/`enter` (`18.798` cands). | **0 hits** (`112.788` evals) |
| **Cruces XOR tipo *TORCHED H34R7S*** (`test_xor_torched_hearts.py`) | Espiral `192` bits CW/CCW, tablero `14×14`, `abba1` (`104` bits) y `abba2` (`40` bits) con rotaciones e inversiones XOR contra llaves del puzzle (`0` salidas ASCII `racha≥12`; `18.960` cands). | **0 hits** (`113.760` evals) |

          
        

        
---

### [exp625] 
          AUDITORÍA 2026-11-17 Exp 625 —
            Descarte de las 3 Vías Restantes sobre `dbbi` (`91 = 7×13`)
          
            
**Script:** `scratch/test_dbbi_3_vias.py` (controles positivos PASS en `ct_phase32.txt` `racha=447` y `ct_phase2.txt` `racha=648`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Vía | Métrica / Alcance | Oráculo AES |
|---|---|---|
| **1. Permutación `p=13`** | Transposición columnar de 13 cols derivada de las 7 filas y sumas de columnas de `dbbi` aplicada sobre `dbbi`, `agda`, `cfob` y `H1+H2`. | **0 hits** |
| **2. Polialfabético `p=13` con `matrixsumlist`** | Vigenère/Beaufort/add mod 9 con `matrixsumlist` (`a0`, `a1`, `rank`) bajo 5 alfabetos no lineales (`abc`, `rev`, `freq`, `spiral`, `col`): máx `IC=0.135287` (< baseline `0.150916`). | **0 hits** |
| **3. Coordenadas `9×9` y *Cosmic Duality*** | `45` pares de `dbbi` en las 36 subgrillas `9×9` del tablero `14×14` y `30` tripletas Base-9 como índices de palabras en `texto.txt` (`253` cands totales). | **0 hits** (`1.518` evals) |

          
        

        
---

### [exp626] 
          AUDITORÍA 2026-11-17 Exp 626 —
            Cierre de `.JQZXW`, Verificación `1539/1539` de Zona B y Barrido Case-Exacto `PHASE31_ANS`
          
            
**Protocolo:** Controles positivos PASS en `gsmg_oracle.py` (`ct_phase32.txt` `racha=447`, `ct_phase2.txt` `racha=648`; + control sintético PBKDF2-10000 `racha=40`). Referencia canónica consolidada en `INDICE_CANONICO_OBJETOS.md`.
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Frente / Auditoría | Resultado Verificado | Oráculo AES |
|---|---|---|
| **Cierre del residuo `.JQZXW` en `VIC_DIGITS`** (149 dígitos) | Conteo exacto contra `VIC_ALPHA_28 = FUBCDORA.LETHINGKYMVPS.JQZXW` (escapes `1, 4`): solo aparecen **21 códigos** (las 21 letras de `fubcd`, `oracle`, `thingky`, `mvps` en `M91`). Los 7 códigos `10(.)` y `44..49(.JQZXW)` tienen **0 apariciones**: `.JQZXW` es relleno alfabético inactivo. | Cierre estructural |
| **Ida y vuelta `1539/1539` en Zona B** (`ct_phase32.txt[447:1986]`) | Beaufort periodo `L=15` con clave `THEMATRIXHASYOU` (`n=(p-k) mod 26`, EBCDIC): **0 conflictos en 1.539/1539 bytes** (26 símbolos únicos) hacia `architect_full_monologue.txt`, descartando bytes ocultos en Zona B. *Diff* de autoría Jrk vs *Matrix Reloaded*: diálogo `you/me`, `worth hundred fourty`, `return to the source codes... reinserting the prime basics`, `select from over 23 ciphers...`, duplicación `yourselfself` y cierre `ciaobellao`. | Verificado 1539/1539 |
| **Case-exacto estilo `PHASE31_ANS` + PBKDF2 + *Cosmic Duality*** | `test_p32_exact_case.py`: `5.904` cands / `23.616` evals (`ct_p32_trailing.txt`, `ct_salphaseion.txt`). `test_cosmic_portada_y_tripleta.py`: `15.150` cands / `60.600` evals (`texto.txt` + tripletas `shabef`). `test_pbkdf2_y_newline.py`: `972` cands / `2.916` PBKDF2-10000 + `5.832` EVP con `\n`. | **0 hits** |

          
        

        
---

### [exp627] 
          AUDITORÍA 2026-11-17 Exp 627 —
            Dissemination Ancho 14 + Primos, Sad Board `2×14` y Anomalía `yourselfself`
          
            
**Script:** `test_exp627_p32_dissemination_sadboard14.py` (controles positivos PASS en `ct_phase2.txt` `racha=648` y `ct_phase32.txt` `racha=447`; `261` strings base → `783` candidatos únicos en modos `raw`, `sha256_hex`, `double_sha256_hex` × `2` objetivos × `2` KDFs = `3.132` evals en `2.55s`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Instrucción / Frente | Transformaciones Evaluadas | Oráculo AES |
|---|---|---|
| **1. Dissemination ancho 14 + *prime basics*** | `M91` (`7×13`) ampliado a `7×14` insertando 7 primos en col 14 y triángulo superior `T_13=91` en `14×14`; lecturas por columnas, filas, serpiente, espiral CW/CCW y diagonales sobre `M91`, `PHASE32_ANS`, `VIC_DIGITS`, `VIC_ALPHA_20` y `VIC_ALPHA_28`. | **0 hits** |
| **2. *Sad board* `2×14` sobre `VIC_ALPHA_28`** | Transposición `2×14` (columnas, espiral CW/CCW, serpiente, desplazamientos `±1/±4/14` e intercambio escapes `1,4`) y re-decodificación de `VIC_DIGITS` (149). | **0 hits** |
| **3. *Raising the stakes* + `yourselfself`** | Duplicaciones de clave/sufijo (`M91+M91`, `...LIVELIVE`, `...principleprinciple`, `ciaobellaociaobellao`, `1111011110`) y tablas/ahogado/jaque continuo sobre el FEN de Fase 3, solas y prefijadas con `PHASE31_ANS`/`PHASE32_ANS`. | **0 hits** (`3.132` evals) |

            
              **🛑 AVISO DE PÉRDIDA DE
                CÓDIGO (2026-11-17)**
              
El script
                `test_exp627_p32_dissemination_sadboard14.py` que produjo las cifras de esta tarjeta
                (`261` strings → `783` candidatos, `3.132` evals)
                **fue sobrescrito por error** en otra sesión que creó un fichero con el mismo
                nombre. **No es recuperable:** no había copia, el fichero no estaba en git y no
                dejó salida en disco. **El resultado de esta tarjeta se mantiene** — la
                descripción de las transformaciones es suficiente para reconstruirlo — pero
                **sus números no son reproducibles hoy**. La verificación independiente de los
                tres mismos frentes quedó en el Exp 628,
                con su propio script.
              
**Reconstruido el
                  2026-11-17:** el fichero
                `test_exp627_p32_dissemination_sadboard14.py` existe otra vez, reescrito
                **desde la descripción de esta tarjeta** (la única fuente que quedó).
                Su cabecera declara que es una reconstrucción y no el original. Conteos de la
                reconstrucción: `246` strings base → `738` candidatos
                → `2.952` evals sobre los 2 candados reales, controles obligatorios
                **PASS** (`447` y `648`), control plantado **VISTO**,
                **`0 aciertos`**. No coinciden con los `261/783/3.132` del
                original, y no tienen por qué: es otro código.
              
**Nota sobre la criba de la
                  reconstrucción:** dio `22` pasos contra `11.6` esperados
                (`z = +3.06`). Auditado: la criba **no tiene sesgo** — con 4
                réplicas de `2.952` contraseñas aleatorias da
                `15, 13, 15, 6` (media `12.25` frente a `11.6`) — y
                **no pierde aciertos**: acepta la contraseña correcta en `200/200`
                candados sintéticos. El `22` es cola alta, y no puede ocultar nada porque
                cada paso de criba se descifra completo y se comprueba.
            
          
        

        
---

### [exp628] 
          AUDITORÍA 2026-11-17 Exp 628
            — Verificación independiente de los 3 frentes del Exp 627, y la frontera de
            autoría del monólogo
          
            
**Script:** `test_exp628_p32_dissemination_sadboard14_verificacion.py` (en la
              raíz del proyecto). **Controles positivos obligatorios con
                `gsmg_oracle.py`:** `ct_phase32.txt` `racha=447` **PASS**
              y `ct_phase2.txt` `racha=648` **PASS** — el script **aborta** si
              alguno falla. Más un **control positivo plantado dentro del propio barrido**.
            
              
                
                
              
              
                
                
              
              
                
                
              
              
                
                
              
              
                
                
              
              
                
                
              
            
| Medición | Resultado |
|---|---|
| Frente 1 (ancho 14 + *prime basics*) / Frente 2 (tablero `2×14`) / Frente 3 (duplicación) | `153` / `14` / `65` = **`232` candidatos únicos** |
| Barrido: 3 modos (`raw`, `sha256_hex`, `double_sha256_hex`) × 2 KDFs × 3 candados | **`4.176` evaluaciones AES** |
| Criba PKCS#7 | `21` contra `16.4` esperados por azar (`0.3921569 %`): `z = +1.1` |
| Control positivo plantado | **VISTO ✔** (y dos ejecuciones seguidas dan `21` idéntico: el script es determinista) |
| Aciertos reales | **0** |

            
**Frontera de autoría del monólogo, medida sobre
                `architect_full_monologue.txt`** (sin reproducir el guión de la
              película, que no está en el repo):
            
              
                
                
                
                
              
              
                
                
                
                
              
              
                
                
                
                
              
            
| Tramo | Offset | Long | % |
|---|---|---|---|
| registro del Arquitecto (paráfrasis de la película) | `0..341` | 341 chars | 22,2 % |
| **texto propio del autor** | `341..1539` | **1.198 chars** | **77,8 %** |

            
El cambio de registro es inequívoco: el tramo acaba en
              `…whichhasledyouinexorablyhere` y el propio arranca en
              `youyouhaventansweredmyquestion`. Offsets de las inserciones del autor dentro del
              fichero: `526` `worthhundredfourty` · `1010`
              `returntothesourcecodes` · `1032`
              `allowingatemporarydissemination` · `1063`
              `ofthecodeyouhopefullycarry` · `1089`
              `reinsertingtheprimebasics` · `1143`
              `selectfromovertwentythreeciphers` · `1198`
              `sevenintertwinedpasswords` · `1248`
              `notethatalsobruteforcingmightberequired` · **`1475`
                `yourselfself`** · `1529` `ciaobellao`.
            
**⚠ Errata corregida del encargo:** se pedía
              `VIC_ALPHA_21 = FUBCDORALTHINGKYMVPS`, que tiene **20** letras porque le falta la
              `E`. Las 21 letras realmente usadas se derivan del tablero
              (`FUBCDORA` + `LETHINGKY` + `MVPS`) y son
              `ABCDEFGHIKLMNOPRSTUVY`. El script las deriva en vez de copiarlas, y comprueba por
              `assert` que el tablero reproduce `M91` antes de barrer.
          
        

        
---

### [exp628-formato-y-preimagen] 
          REGLA VERIFICADA 2026-11-17 Reglas de Formato `/(..., connected enf)` y Preimagen Exacta `89727c59...`
          
            
**Fuentes verificadas:** `hj_docs_WALKTHROUGH.md` (L639–L1149), `ct_phase2.txt`, `ct_phase3.txt` y `generar_indice_canonico.py` (con `assert` de SHA-256).
            
              
                
                
              
              
                
                
              
              
                
                
              
              
                
                
              
              
                
                
              
              
                
                
              
            
| Elemento / Marcador | Regla Exacta y Significado Verificado |
|---|---|
| `/(aaa, connected enf)` y `/(aa,connected enf)` | Todo en **minúsculas** (`aaa` / `aa`) y **sin espacios** ni puntuación (`connected enf` = *end/no spaces*). Aparece en `causality` (Parte 1) y en los 3 párrafos de `ct_phase3.txt`. |
| `/(aBa, connected enf)` | Conservar **mayúsculas/minúsculas mixtas** (`aBa`) y **sin espacios**. Usado en Parte 6 (`0x736B...656854`, prefijo `0x` en minúscula + hex en MAYÚSCULAS). |
| `/(aBa, connected not enf)` | Conservar **mayúsculas/minúsculas mixtas** (`aBa`) y **mantener los espacios** (`connected not enf`). Usado en Parte 7 (FEN `B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1`, con `0 1` manual en lugar de `1 1`). |
| `"the ...... is ours"` (`ct_phase3.txt`) | Los 6 puntos representan **`choice`** (*"the choice is ours"*, película de Jacque Fresco / *The Venus Project*), opuesto a la causalidad del Merovingio. |
| Preimagen de `89727c59...` (Salto Decentraland) | `HASHTHETEXT` es la instrucción (`sha256` = `5968dc5e...`). La preimagen exacta de `89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` es `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` (**59 chars**: todo MAYÚSCULAS, sin punto en `GSMG.IO`, sin espacios y **sin `\n` final**; con `\n` da `8784851d...`). |

          
        

        
---

### [exp629] 
          AUDITORÍA 2026-11-17 Exp 629 —
            Forense `ct_urlblob.txt`, Post-fix `ct_phase3.txt`, `#66961` (`yourselfself`) y `#2017` (Direcciones)
          
            
**Script:** `test_exp629_jrk_66961_yourselfself_and_direction.py` (controles positivos PASS en `ct_phase2.txt` `racha=648` y `ct_phase32.txt` `racha=447`; `1.580` candidatos únicos × `4` candados [`ct_p32_trailing.txt`, `ct_salphaseion.txt`, `ct_cosmic.txt`, `ct_urlblob.txt`] × `2` KDFs = `12.640` evals en `16.81s`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Auditoría / Frente | Resultado Verificado | Oráculo AES |
|---|---|---|
| **TAREA 1 · Forense `ct_urlblob.txt`** (salt `74c974e3f92e64b5`) | `112` B raw (`Salted__` + `8`B salt + `96`B CT = **6 bloques AES exactos**, entropía `6.2854` bits/byte). No estaba activo en `gsmg_oracle.py` (`False`); reincorporado como 4.º candado. | Verificado (4.º candado) |
| **TAREA 2 · Versión pre/post-fix `ct_phase3.txt` y `ct_phase32.txt`** | Solo existe 1 copia de cada archivo (`ct_phase3.txt` `5.484` B `sha256=09bd77184746fa3d`; `ct_phase32.txt` `3.264` B `sha256=ea43156b6c294bb0`). En `ct_phase3.txt` figura `giveit` en offset `441` (`givetit=-1`): versión post-fix. | Verificado |
| **TAREA 3 · Operación `#66961` y `#2017` sobre los 4 candados** | `yourself`/`yourselfself` literales y reemplazo de `the you`; auto-aplicación Beaufort/Vigenère/XOR (`X` vs `rev(X)` y rotaciones `1..14`) sobre `M91`, `THEMATRIXHASYOU`, `PHASE32_ANS`, `ciaobellao`, `VIC_DIGITS` y `the function of the you...`; duplicaciones estilo `yourselfself`; lecturas inversas `ZONA_C→B→A` y `[::-1]`. | **0 hits** (`12.640` evals) |

          
        

        
---

### [exp630] 
          AUDITORÍA 2026-11-17 Exp 630 —
            Retorno Fase 3.2 → `puzzle.png` (`SALPH_ENTRY_PREIMAGE`), `#66961` y Auditoría `ct_urlblob.txt`
          
            
**Script:** `test_exp630_first_piece_return_and_urlblob_audit.py` (controles positivos PASS en `ct_phase2.txt` `racha=648` y `ct_phase32.txt` `racha=447`; `gsmg_oracle.py` actualizado con `DEFAULT_ORACLE_TARGETS` de 4 candados incluyendo `ct_urlblob.txt`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Frente / Auditoría | Alcance Verificado | Oráculo AES |
|---|---|---|
| **1. Retorno `aBa, connected enf` (`puzzle.png` ↔ Fase 3.2)** | Cruces de `SALPH_ENTRY_PREIMAGE` (`GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`), sus mitades, `17ucy...`, `HASHTHETEXT`, `89727c59...` y `theseedisplanted` con `PHASE32_ANS`, `THEMATRIXHASYOU`, `ciaobellao`, `M91`, `VIC_DIGITS` y `FUBCDORA...` (`886` cands en `raw`/`sha256_hex`/`dsha256_hex`). | **0 hits** |
| **2. Acertijo `#66961` sobre argumento de función** | `X+X`, `X+" "+X`, `sha256(X)+X`, `X+sha256(X)` para `you`, `yourself`, `yourselfself`, `theone`, `neo`, `1GSMG1JC...` y `M91`. | **0 hits** |
| **3. Auditoría `ct_urlblob.txt` (salt `74c974e3f92e64b5`)** | `1.531` candidatos únicos (incl. objetos de `INDICE_CANONICO_OBJETOS.md` y `CANDIDATOS_P32_TRAILING.txt`): `8.378` evals EVP (`sha256`/`md5`) + `160` evals PBKDF2-10000 en `9.24s`. | **0 hits** (`8.538` evals) |

          
        

        
---

### [dossier-630b] 
          DOSSIER 2026-11-17 Dossier Integral —
            Origen `ct_urlblob.txt`, §3.2 Íntegra, `CREATOR-INTEL` (`C/B/H/O`) y 5 HTMLs («Source Codes»)
          
            
**Script:** `generar_dossier_intel_y_f32.py` → **Salida:** `DOSSIER_FASE32_Y_OBJETOS_INTEL.md` (`55.189` caracteres / `731` líneas; controles positivos PASS en `gsmg_oracle.py`: Fase 3.2 `racha=447`, Fase 2 `racha=648`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Bloque del Dossier | Contenido Verificado y Consolidado | Estado |
|---|---|---|
| **1. Origen `ct_urlblob.txt`** | `152` B64 (`112` B raw, salt `74c974e3f92e64b5`, `96` B CT = `6` bloques AES, entropía `6.3764` bits/byte). Cita literal de `hj_docs_WALKTHROUGH.md` (§9.8 L2087) y entrada `urlblob-4th-orphaned-blob-salt-74c974e3` de `hj_content_attempts.js`: ruta hex capturada en Wayback CDX el `2026-02-07` (`gsmg.io/53616c7465645f5f74c974e3f92e64b5...0607`), cuyo servidor real devuelve HTTP `404` de `9` B idéntico a una ruta inventada. **Cierre confirmado:** validado como **RETIRADO** (no es pieza del autor; son **3** candados reales, no 4). | **RETIRADO (Cerrado)** |
| **2. Sección §3.2 íntegra** | Volcado literal completo de `hj_docs_WALKTHROUGH.md` (§3.2.0 a §3.2.5, L1275–1549): Zonas A, B (EBCDIC `cp1141` + Beaufort `THEMATRIXHASYOU`), C (VIC 149 dígitos) y D (`p32_trailing`, salt `b45a5e3d827593ca`, 80 B). | Documentado |
| **3. Tablas `CREATOR-INTEL`** | Volcado textual completo de `hj_docs_CREATOR-INTEL.md`: reglas duras y pistas estructurales `C1..C27`, *Banter Graveyard* `B1..B8`, *Hintbook* `H1..H9` y *Openbook* `O1..O19`. | Documentado |
| **4. Inventario HTML («Source Codes»)** | Escaneo de los 5 HTMLs del puzzle (excluyendo `MAPA_GSMG*.html`): `theseedisplanted.html` (856 B), `gsmg_home.html` (36.419 B, 3 `data-*`, script Matrix), `gsmg_puzzle.html` (18.983 B), `sowut.html` (16.900 B, 4 `data-*`, `sowut-data.js`) e `index_walkthrough.html` (5.110 B, 2 comentarios). | Documentado |

          
        

        
---

### [exp631] 
          AUDITORÍA 2026-11-17 Exp 631 —
            VIC-22 limpio (`FUBCDORACLETHINGKYMVPS`), retorno a `theseedisplanted.html` y gramática bimodal `O2+O3+O5`
          
            
**Script:** `test_exp631_clean_vic22_sourcecode_and_salph_too.py` (controles positivos PASS: `ct_phase2.txt` `racha=648` y `ct_phase32.txt` `racha=447`; `14.614` candidatos únicos × `4` candados [`ct_p32_trailing.txt`, `ct_salphaseion.txt`, `ct_cosmic.txt`, `ct_urlblob.txt`] × `2` KDFs = `116.912` evals en `128.50s`).
            
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
              
                
                
                
              
            
| Frente Evaluado | Alcance Verificado | Oráculo AES |
|---|---|---|
| **1. Alfabeto VIC-22 limpio** (`FUBCDORACLETHINGKYMVPS`) | `840` candidatos (sin `.` ni `.JQZXW` de dCode): literales, cadenas ordenadas de Fase 3.2 (`Why` + `THEMATRIXHASYOU` + `1141/cp1141` + `ciaobellao` + `14` + `VIC22` + `M91`, solas y con `PHASE32_ANS`/`PHASE31_ANS`) y recodificación VIC con todas las combinaciones `C∈{5,10}` en `M91` (`C='5'` reproduce exacto `VIC_DIGITS`). | **0 hits** (`6.720` evals) |
| **2. Retorno a `theseedisplanted.html` + primos básicos** | `1.155` candidatos: comentario `little bunny hunter`, `/phase1verification`, las 8 imágenes (`black_banking - war.png`..`red_t.png`), prefijos `blackblueblueblueredredredred`/`134`/`KBBBRRRR`, `WARNING LOGIC CAN YOU DIG IT`, y diseminación temporal de `M91`/`PHASE32_ANS` reinsertando `2357` / `2,3,5,7` / `479484`. | **0 hits** (`9.240` evals) |
| **3. Gramática bimodal `O2+O3+O5`** (`thispassword` + `shabef(H)` + `enter` + `shabef(A)`) | `12.619` candidatos: ambos operandos en `sha256_hex` (`H2` `5ac40783...`, `PHASE1_ANS`, `followthewhiterabbit`, `SALPH_ENTRY_PREIMAGE` × respuestas canónicas, `M91`, `479484`, `6108766...`, `HASHTHETEXT`, `89727c59...`), separadores `enter` (`\n`, `\r\n`, `"enter"`, `""`, `" "`), posiciones de `thispassword`, HMAC-SHA256 y XOR. | **0 hits** (`100.952` evals) |

          
        

        
---

### [cierre-metodologico-post-exp631] 
          **Cierre Metodológico post-EXP 631 — Fin de barridos AES ciegos y estado real del tablero:**
          
            
- **1. Cierre definitivo de `ct_urlblob.txt`:** Aunque en `EXP 629`/`630` se reabrió en `gsmg_oracle.py` para auditar su estructura OpenSSL de 112 B, el Bloque 1 del Dossier (`hj_content_attempts.js` + Wayback CDX `2026-02-07` + `404` de 9 B) confirmó al 100 % que es una ruta de comunidad y no del autor. **Son 3 candados reales** (`ct_p32_trailing.txt`, `ct_salphaseion.txt`, `ct_cosmic.txt`).
            
- **2. Corrección histórica VIC-22:** Queda probado que Jrk nunca escribió el punto de `ORA.LE` ni `.JQZXW` (artefactos de `dCode.fr`); la cadena real es `FUBCDORACLETHINGKYMVPS` (22 letras) y codificar `M91` con `C='5'` reproduce exacto `VIC_DIGITS`.
            
- **3. Prohibición de fuerza bruta con piezas conocidas (Ley #1):** Con `EXP 631` (`116.912` evals → `0` hits) queda demostrado que mezclar cadenas ya escritas viola la Ley #1 de respuestas externas. **Prohibido lanzar más barridos AES** hasta obtener una pieza nueva por lógica humana en los **2 únicos frentes reales abiertos**:
              
                
- **Ruta 1 (`ct_p32_trailing.txt`):** Traducir el concepto externo de *«Raising the stakes without extra chances of winning... on a sad board but as wide as the first one seen»*.
                
- **Ruta 2 (`SalPhaseIon` / `ct_cosmic.txt`):** Encontrar la operación clásica exacta que decodifica `dbbi` (91 letras `a..i`) y `faed` (570) a inglés legible **antes** de tocar AES (Reglas C5, C6, C7 y C9).

*(Generado en 1235.22s)*
