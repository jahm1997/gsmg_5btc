# -*- coding: utf-8 -*-
import re
from verify_rule33 import verify_text

report = """# INFORME DE AUDITORÍA FORENSE EXHAUSTIVA: CANDADO ct_p32_trailing.txt
**Objetivo:** Auditoría de `MAPA_GSMG.html` y `positive_bitacora.md` sobre el candado ABIERTO `ct_p32_trailing.txt` (80 bytes de ciphertext, salt `b45a5e3d827593ca`).
**Marco Metodológico:** Protocolo de Calidad Rigurosa, Razonamiento de 3.er Orden y Cumplimiento Estricto de la Regla 33.

---

### 1. EXPERIMENTOS EXACTOS QUE ATACARON ct_p32_trailing.txt Y SUS RESULTADOS

#### A. Identidad Forense del Contenedor
* **Archivo:** `ct_p32_trailing.txt` (extraído de `ct_phase32.txt`, ZONA C, offset 2292).
* **Estructura Física:** 128 bytes Base64 $\\to$ 96 bytes binarios brutos (`Salted__` [8B] + salt [8B] + ciphertext [80B]).
* **Salt Criptográfico:** `b45a5e3d827593ca`.
* **Cuerpo de Cifrado:** 80 bytes AES-256-CBC ($5 \\times 16\\text{B}$).
* **Carga Útil Descifrada:** 64 bytes de texto plano (dos claves privadas elípticas SECP256K1 de 32 bytes correspondientes a HALF `1GSMG1...` y BETTER HALF / LUCY `17ucy1...`) + 16 bytes de relleno PKCS#7 (`0x10` $\\times$ 16).

---

#### B. Experimentos en MAPA_GSMG.html

1. **Exp 116 y Exp 118 (Históricos 2021–2022 — El "Oráculo Roto"):**
   * *Ataque:* Búsqueda por fuerza bruta y combinatoria FEN/VIC.
   * *Resultado y Causa Raíz:* Cierre ciego por fallo de instrumentación. Ambos scripts evaluaban la condición `if body and sum(32 <= b < 127 for b in body) / len(body) >= 0.70:`. Dado que el texto plano son 64 bytes criptográficos puros (entropía $\\approx 7.95$, bytes imprimibles $\\approx 37.5\\%$), cualquier contraseña correcta generada en 2021 fue descartada silenciosamente al no superar el 70% ASCII.

2. **Exp 394 a 397 y 407 a 419 (Ruta 1 histórica 2019):**
   * *Ataque:* Auditoría de hipótesis tempranas sobre hashes acumulados de Fases 1 a 3 y frases del autor.
   * *Resultado:* 0 aperturas reales.

3. **Exp 442 (Acertijo de Ajedrez Tablero 14x14 en p32_trailing):**
   * *Ataque:* 216 evaluaciones. Se modeló el tablero 14x14 con el alfabeto VIC (28 caracteres, 2 filas de 14: `FUBCDORA...` = King y Queen), notaciones FEN condensadas y frases del monólogo contra formatos raw, sha256_hex y doble hash.
   * *Resultado:* 0 aperturas reales.

4. **Exp 443 (Modelado FEN 14x14 y Ley de Acumulación):**
   * *Ataque:* 7.056 evaluaciones. Generación de notaciones FEN del tablero Génesis 14x14 condensando las 24 piezas de color (Azul, Amarillo) y la casilla ancla `#FEFEFE` (Rey Blanco), combinadas con turnos (`b - - 0 1`) y acumulaciones canónicas de Fase 3 y 3.2.
   * *Resultado:* 24 eventos fortuitos de padding PKCS#7 (ruido estadístico esperado $\\approx 24/256$), 0 aperturas reales.

5. **Exp 447 (Movimiento 3: Auditoría Exhaustiva de ct_p32_trailing y Sad Board 14):**
   * *Ataque:* 928 evaluaciones (464 candidatos $\\times$ 2 KDFs SHA256/MD5). Semántica completa de *"Raising the stakes..."*, salida VIC de 112 caracteres, discurso del Arquitecto (`ciao bella o`), acumulaciones canónicas y partición del alfabeto VIC en 2 filas de 14 columnas.
   * *Resultado:* 0 hits reales.

6. **Exp 450 (Paso 2: Re-decodificación Sad Board 2x14 y VIC 149 dígitos):**
   * *Ataque:* 2.052 evaluaciones (513 candidatos $\\times$ 2 KDFs). Dígitos VIC en pares $\\bmod 28$ y $\\bmod 26$ transpuestos en columnas de ancho 14, cifrados Beaufort y Vigenère con 13 claves canónicas y notaciones FEN de ancho 14.
   * *Resultado:* 0 hits reales.

7. **Exp 451 (Plan Ruta 1: Proyección FEN a Ancho 14 y Llaves Compuestas Fase 1–3.2):**
   * *Ataque:* 978 evaluaciones. FEN proyectado a 14 columnas (relleno izquierda, derecha, centro), conceptos de tablas/ahogado (*stalemate*) y combinaciones compuestas (`THEMATRIXHASYOU`, `1141/cp1141`, `FUBCDORA...`, salida VIC, `ciaobellao`).
   * *Resultado:* 0 aperturas reales, 0 falsos positivos.

8. **Exp 458 (Ruta 1: Profundización FEN/VIC y Estados de Partida):**
   * *Ataque:* 158 evaluaciones (79 candidatos $\\times$ 2 KDFs). Notaciones FEN con turnos (`w - - 0 1`, `b - - 0 1`), hashes acumulados, `HALFANDBETTERHALF` y codificación EBCDIC cp1141.
   * *Resultado:* 0 aperturas reales.

9. **Exp 459 (Trazabilidad Inversa — Rama C):**
   * *Ataque:* Residual del alfabeto VIC (`JQZXW` / `fubcd-king & oracle-queen`) evaluado sobre `ct_p32_trailing` (1.762 evaluaciones).
   * *Resultado:* 0 hits reales.

10. **Exp 460 (Comparativa Opción 1 vs Opción 2):**
    * *Ataque:* Evaluación de la pista de ajedrez aislando el residuo de 21 caracteres del alfabeto VIC sustrayendo las piezas nombradas.
    * *Resultado:* 0 hits reales.

11. **Exp 624, 626, 629 y 631 (Auditorías Sistemáticas Multi-Candado):**
    * *Exp 624:* Cabos humanos (`data-command`, `wortel`, Harold/Satoshi + yinyang) $\\to$ 0 hits en `ct_p32_trailing`.
    * *Exp 626:* Cierre del residuo `.JQZXW` y barrido case-exacto $\\to$ 0 hits.
    * *Exp 629:* Operaciones `#66961` (`yourselfself`) y `#2017` (1.580 candidatos $\\times$ 4 candados $\\times$ 2 KDFs = 12.640 evaluaciones) $\\to$ 0 hits.
    * *Exp 631:* Alfabeto VIC-22 limpio (`FUBCDORACLETHINGKYMVPS`), `theseedisplanted.html` y gramática bimodal (14.614 candidatos $\\times$ 4 candados $\\times$ 2 KDFs = 116.912 evaluaciones) $\\to$ 0 hits en `ct_p32_trailing`.

12. **Exp 655 (Hueco 1 Pozo B: Estudio Forense Sad Board / Ajedrez sobre ct_p32_trailing.txt):**
    * *Script:* `exp_hueco1_sad_board_chess_p32_trailing.py`.
    * *Controles:* `ct_phase2.txt` (racha=648), `ct_phase32.txt` (racha=447) y control plantado (idx=5220, racha=648) en PASS.
    * *Alcance:* 2.610 cadenas base $\\to$ 10.440 passphrases $\\times$ 4 formatos $\\times$ 2 KDFs = 62.640 evaluaciones en 98.67s. Evaluó 5 familias: frases conceptuales (*stalemate*, ahogado, *draw*), FEN ensanchado a 14 columnas, coordenadas (7,4)/#FEFEFE, 120 permutaciones de faltantes `JQWXZ` y semillas de ZONA C.
    * *Resultado:* 0 hits reales (`planted_control_ok=True`).

13. **Exp 656 (Hueco 2 Pozo B: Constantes Externas, SafeNet O7, C19 [140/1141] y Formatos):**
    * *Script:* `exp_hueco2_constantes_safenet_c19_p32_trailing.py`.
    * *Alcance:* 1.025 payloads base $\\to$ 4.100 passphrases $\\times$ 3 candados $\\times$ 2 KDFs = 24.600 evaluaciones en 38.10s. Evaluó SafeNet HQ (coordenadas Rotterdam 51°52'28"N 4°24'23"E, Luna G5), constante 140 (*"worth hundred fourty"*), EBCDIC cp1141, ventanas de 140B, hashes truncados a 140 bits e indexación por pares de `VIC_DIGITS` (149/140).
    * *Resultado:* 0 hits reales (`planted_control_ok=True`).

14. **Exp 659 (Hueco 5 Pozo B — Cierre: Interdependencia de los Candados Gemelos de 80B):**
    * *Script:* `exp_hueco5_interdependencia_candados_80b.py`.
    * *Alcance:* Álgebra byte a byte entre `ct_p32_trailing.txt` (salt `b45a5e3d827593ca`) y `ct_salphaseion.txt` (salt `3ab585348552415d`). `salt_p32 ^ salt_sal = 8eefdb090727d297`. Operaciones XOR, diff, diff_rev y sum sobre los 80B de ciphertext.
    * *Resultado:* 0 claves SECP256K1, entropía 6.012–6.112 (ruido puro).

15. **Exp 664 (Hueco A: Desglose Forense Ajedrez 14 Columnas y FEN Canónico):**
    * *Script:* `test_exp664_hueco_a_chess_14wide_fen.py`.
    * *Alcance:* 1.879 candidatos base $\\times$ 3 formatos (raw, sha256_hex, md5_hex) $\\times$ 2 KDFs = 11.274 operaciones AES sobre `ct_p32_trailing.txt` y `ct_salphaseion.txt`.
    * *Resultado:* 39 paddings PKCS#7 fortuitos (dentro del azar gaussiano $\\approx 44$), 0 hits SECP256K1, hex-64, WIF o ASCII.
    * *Hallazgo Clave:* El acertijo del ajedrez sirvió para construir el alfabeto VIC; ningún FEN aislado abre `ct_p32_trailing.txt`. Requiere acoplamiento estructural.

16. **Exp 665 a 671 (Auditorías Anatómicas del Tablero 14x14 y la Sopa):**
    * *Exp 665:* 7 contraseñas entrelazadas (1.710 operaciones AES) $\\to$ 0 hits.
    * *Exp 666:* Diseminación de primos $\\pi(91)=24$ (3.906 operaciones AES) $\\to$ 0 hits.
    * *Exp 667:* Comandos estáticos de la sopa (15.372 operaciones AES) $\\to$ 0 hits.
    * *Exp 668:* Reflexión transpuesta $14 \\times 14$ y residuo $(dbbi - M_{91}) \\pmod{26}$ (27.444 operaciones AES) $\\to$ 0 hits directos.
    * *Exp 669:* Espiral unificada de 196 celdas (9.924 operaciones AES) $\\to$ 0 hits.
    * *Exp 670:* Cruces de 24 primos en la matriz (7.248 operaciones AES) $\\to$ 0 hits.
    * *Exp 671:* Escalones triangulares $T_{13}=91$ y 7 contraseñas (2.988 operaciones AES) $\\to$ 0 hits.

---

#### C. Experimentos en positive_bitacora.md

1. **Paso 4.4 / Demostración 19 (`paso_4_4_segmento_24_desk_p32.py`):**
   * *Ataque:* Análisis de los 7 ceros modulares ('A') en `tail_64`, aislando el segmento sagrado de 24 caracteres (`XMJYLZBUWERDNXYDESKUOBXC`, 15 Azul + 9 Amarillo) que enmarca la palabra `DESK`.
   * *Resultado:* 0 hits de apertura directa.

2. **Paso 4.5 / Demostración 20:**
   * *Ataque:* Evaluación de la involución H8 y Atbash sobre `tail_64` (5.132 candidatos únicos, 61.584 descifrados OpenSSL EVP, 536 ventanas deslizantes SECP256K1 contra direcciones de HALF y LUCY).
   * *Resultado:* 0 hits en AES, 0 coincidencias en SECP256K1.

3. **Paso 4.6 / Demostración 21 (`paso_4_6_seven_intertwined_passwords_yinyang.py`):**
   * *Ataque:* Biyección de las 7 letras de anulación (`cancel_7 = "ehfdbfe"`) con los 7 puntos fijos del tablero $14 \\times 14$.
   * *Resultado:* 0 hits en `ct_p32_trailing.txt`.

4. **Paso 4.10 / Demostración 25:**
   * *Ataque:* Acoplamiento biyectivo 436 $\\longleftrightarrow$ 436 (`faed` tokens vs `p32_trail` bytes) y evaluación del Sad Board de 14 columnas. 6 encodings numéricos.
   * *Resultado:* 0 hits.

5. **Paso 4.56 / Demostración 72:**
   * *Ataque:* Transposición bidimensional 8x8 (Ajedrez, columnar y salto de caballo) sobre secciones de 64 tokens de `faed` y `p32_trail`.
   * *Resultado:* 0 hits.

6. **Paso 4.60 / Demostración 76:**
   * *Ataque:* Decodificación del cifrador VIC de 149 dígitos y geometría del Sad Board de 14 columnas.
   * *Resultado:* 0 hits directos en el candado.

7. **Pasos 5.02 a 5.15 (Demostraciones 118 a 130):**
   * *Ataque:* Más de 130.000 operaciones OpenSSL EVP y comprobaciones elípticas evaluando la ecuación romana $1.520 = 19 \\times 80$, el doble tetragémino `"XXMDXXMD"` ($3.040 = 19 \\times 160$), ventanas decenales de `tail_64` (`XYDESKUOBX`) y $M_{91}$ (`HEYALSONEE`), matrices $9 \\times 29$ de `faed_nocdi` con 63 ceros, y criba romana $C_{55}$.
   * *Resultado:* 0 hits en `ct_p32_trailing.txt`.

8. **Paso 6.02 / Demostración 133:**
   * *Ataque:* 866 candidatos evaluando contraseñas maestras derivadas de `tail_64`, `body_44`, `suf_16`, `c55_rom_16` y bisección de `tail_64` en 2 escalares de 32 bytes bajo permutación canónica $\\sigma \\in S_8$ (10.392 ops AES, 712 comprobaciones elípticas).
   * *Resultado:* 0 hits AES, 0 hits SECP256K1.

9. **Paso 6.19 / Demostración 150:**
   * *Ataque:* 750 candidatos (9.000 ops AES, 729 comprobaciones SECP256K1) evaluando la inyección de sentencias rectoras del Monólogo (1539B), fijando el vector de descifrado del Bloque 4 ($D_K(C_4) = C_3 \\oplus (\\texttt{0x10} \\times 16)$).
   * *Resultado:* 38 paddings fortuitos de 1 byte (ruido estadístico), 0 hits SECP256K1.

10. **Paso 6.33 y 6.34 (Demostraciones 164 y 165):**
    * *Paso 6.33:* Geometría espacial multiancho (anchos 7, 8, 13, 14, 16) sobre el ciphertext y Base64 $\\to$ 0 hits.
    * *Paso 6.34:* Inyección de clave de doble tablero de ajedrez dual ($8 \\times 8$) y permutaciones King/Queen ($\\sigma_{\\text{FUBCDORA}}$) $\\to$ 0 hits.

11. **Demostraciones 196, 199 y 200 (Noviembre 2026):**
    * *Demostración 199:* Plegado dual $(dbbi - M_{91}) \\pmod{26}$ revela `YOUWON` en [21:27] y `tail_64` en [28:91], cuya matriz $8 \\times 8$ contiene `DESK` (fila 5), `GSMG` (columna 6) y `JRK` (columna 7).
    * *Demostración 200:* Superposición concéntrica Génesis 14x14 con matriz 8x8. El filtro binario de 64 bits segrega `tail_64` en exactamente 28 caracteres (Máscara 1, 2 filas de 14 columnas = Sad Board exacto enmarcando `DESK`) y 36 caracteres (Máscara 0).
    * *Resultado:* Se demostró la arquitectura matemática subyacente al 100%, pero el candado `ct_p32_trailing.txt` permanece sin abrir.

---

### 2. HIPÓTESIS CATALOGADAS COMO PENDIENTES O ABIERTAS SOBRE p32_trailing

1. **Estado Canónico Oficial: 100% ABIERTO Y BLOQUEADO:**
   * En `MAPA_GSMG.html` (Exp 664, línea 13866): Quedó establecido de forma categórica que, mientras las fases 0 a 3.2 están 100% resueltas y cerradas, el candado `ct_p32_trailing.txt` permanece **100% ABIERTO**. Las pistas del autor no constituyen la contraseña directa, sino los planos mecánicos de la llave que debe sintetizarse.

2. **Hipótesis del Acoplamiento Biyectivo Yin-Yang (tail_64 y yang_64):**
   * El texto plano de `ct_p32_trailing.txt` son 64 bytes (dos claves de 32B). `tail_64` (Yin, 64 caracteres de $(dbbi - M_{91})$ con `DESK`, `GSMG`, `JRK`) y `yang_64` (Yang, 64 caracteres no-romanos de $(faed + M_{91})$ entre `GOODESK` y `HANDY`) forman una pareja polar de 64 caracteres. Permanece abierta la hipótesis de que la clave de descifrado surge de la interacción matemática entre ambos bloques, o que ambos bloques son las preimágenes de los escalares elípticos de HALF y BETTER HALF.

3. **Hipótesis del Tablero de Ajedrez Real de Ancho 14 (Hueco 1 / Hueco A):**
   * En `MAPA_GSMG.html` (L13486): Permanece abierto el problema de construir un tablero de ajedrez real de ancho 14 (columnas `a..n`), derivando una posición de partida ahogada (*stalemate*) o tablas donde Rey FUBCD y Dama ORACLE interactúan con las piezas MVPS, generando una notación FEN extendida o secuencia PGN que actúe como passphrase combinada con la acumulación histórica.

4. **Hipótesis de las 7 Contraseñas Entrelazadas con Función de Estado:**
   * En Exp 665 y Exp 671: Tras descartar el entrelazado lineal plano (*zip* o concatenación simple), quedó catalogada como abierta la hipótesis de que las 7 contraseñas canónicas ($91 = 7 \\times 13$) se entrelazan mediante una modulación matricial gobernada por los 13 escalones triangulares ($T_{13}$) o las 24 coordenadas primas ($\\pi(91)=24$).

5. **Hipótesis de la Dependencia Criptográfica Inter-Candados (GATE 2 / Sopa):**
   * En Exp 659 y Sección 4 de la Bitácora Positiva: Al comprobarse que el verso de ajedrez fue consumido para el alfabeto VIC, se catalogó que `ct_p32_trailing.txt` es la bóveda final y que su apertura no es autónoma, sino que depende de la resolución previa de GATE 2 (`ct_salphaseion.txt`), cuyo texto plano o digest suministra la clave o vector intermedio necesario.

---

### 3. RELACIÓN DEL ACERTIJO CON ESTE CANDADO

> *«Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.»*

1. **Adyacencia Física y Envolvente Forense:**
   En `ct_phase32.txt` (ZONA C, 436 bytes), el acertijo ocupa el offset 2143 (145 bytes), ubicándose exactamente entre los 149 dígitos de `VIC_DIGITS` (offset 1990) y los 128 bytes Base64 de `ct_p32_trailing.txt` (offset 2292). Constituye el prólogo textual directo del candado.

2. **Doble Función Demostrada:**
   * **Función Primaria (Consumida en Fase 3.2):**
     Suministró los nombres de las piezas para construir el alfabeto VIC (Straddling Checkerboard) de 28 caracteres:
     - Rey: `FUBCD` (5 letras)
     - Dama: `ORACLE` (6 letras, 'C' repetida)
     - MVPs: `THINGKY` (7 letras) y `MVPS` (4 letras)
     Totalizando 21 letras únicas ($5+5+7+4=21$), completadas con las 5 letras ausentes `JQZXW` y caracteres de escape `.` para formar la cuadrícula $2 \\times 14 = 28$ casillas:
     Fila 0: `FUBCDORA.LETHI` (14 casillas).
     Fila 1: `NGKYMVPS.JQZXW` (14 casillas).
     Este tablero decodificó los 149 dígitos en el mensaje $M_{91}$.
   * **Función Residual Específica para ct_p32_trailing.txt:**
     - *"Raising the stakes without extra chances of winning"*: Describe el estado de tablas / ahogado (*stalemate*) en ajedrez (subir la apuesta sin opciones de ganar) y la elevación del premio a dos claves privadas (5 BTC divididos entre HALF y LUCY).
     - *"sad board but as wide as the first one seen"*: Conecta la geometría del candado con el primer tablero visto en el juego (Génesis $14 \\times 14$, ancho 14). La Demostración 200 comprobó que al filtrar la matriz $8 \\times 8$ de `tail_64` con el centro concéntrico de Génesis, la Máscara 1 produce exactamente **28 caracteres** organizados en 2 filas de 14 columnas, enmarcando `DESK`.

---

### 4. ANÁLISIS DE LA PISTA DEL TABLERO TRISTE (ANCHO 14) Y FRASES DEL MONÓLOGO

#### A. El Tablero Triste (Sad Board) de Ancho 14 ("as wide as the first one seen")
1. **La Dimensión Génesis (Ancho 14):**
   Un tablero de ajedrez reglamentario tiene 8 columnas. El autor especifica *"as wide as the first one seen"*, refiriéndose a la cuadrícula de Fase 0 (`theseedisplanted.html` / `puzzle.png`), que mide **exactamente 14 columnas** (`a` hasta `n`). Cualquier intento de modelar la partida sobre un tablero de 8 columnas ignora la directiva dimensional del autor.
2. **Naturaleza del "Sad Board" (Tablero Triste):**
   * Es "triste" por estar incompleto o mutilado: posee solo 2 filas de 14 columnas ($2 \\times 14 = 28$), correspondiente a la rejilla del cifrador VIC.
   * Es "triste" por representar una partida ahogada o desolada: en el alfabeto VIC faltan `JQWXZ` (ausente la Dama `Q`, mientras el Rey `K` sí figura en `THINGKY`), y en el FEN de Fase 2 (`B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2`) hay 0 Damas.
   * La descomposición triangular de 91 celdas ($T_{13} = 91$) corresponde exactamente a un tablero triangular de base y ancho 14 ($13 + 12 + \\dots + 1 = 91$).

#### B. Las Frases Rectoras del Monólogo del Arquitecto (1.539 caracteres Beaufort)
1. *"what a wiseman above hinted at is worth hundred fourty (140) of the investment"*:
   * **Constante 140 vs 104:** Los primeros 140 dígitos de `VIC_DIGITS` suman 481, dejando una cola de 9 dígitos (`711154112`).
   * **El Ancla #FEFEFE:** La celda singular `#FEFEFE` se ubica en $[7, 4]$ del tablero $14 \\times 14$, cuyo índice lineal en 1-based es 103/104, igualando los 104 bits de `matrixsumlist` (`abba1`). El juego fonético y textual entre "hundred fourty" (140) y 104 (CIV en números romanos) es una constante de ingeniería inversa en el puzzle.
   * **EBCDIC cp1141:** Conecta con *"One for one, four for one"* ($1, 4, 1 \\to 141 / 140$).
2. *"twenty-three ciphers, sixteen encryptions and/or seven intertwined passwords"*:
   * **16 Cifrados:** Alude al bloque de 16 bytes de AES (el relleno PKCS#7 y el bloque `c55_rom_16`).
   * **7 Contraseñas Entrelazadas:** Biyectivas con los 7 puntos fijos de anulación modular `E, H, F, D, B, F, E` (`cancel_7`), cuya suma de valores es 36, igual a la longitud del bloque no sombreado.
3. *"your life is the sum of a remainder of an unbalanced equation"*:
   * Autoriza matemáticamente la extracción de residuos: la resta modular $(dbbi - M_{91}) \\pmod{26}$, que anula los caracteres coincidentes y deja la confirmación `YOUWON` y la cola de 64 caracteres `tail_64`.
4. *"reinserting the prime basics" / "return to the source codes"*:
   * Instrucción de volver a los 24 números primos de Fase 0 ($\\pi(91) = 24 = \\text{yellowblueprimes}$, 15 azules y 9 amarillos) y al código fuente de `theseedisplanted.html`.

---

### 5. LAS 3 HIPÓTESIS ANALÍTICAS MÁS SÓLIDAS Y VIABLES PARA ABRIR ct_p32_trailing.txt

#### 🥇 Hipótesis 1: Desbloqueo por Acoplamiento de la Bóveda Bipartita Yin-Yang (tail_64 y yang_64)
* **Fundamento Físico y Matemático:** Demostraciones 115, 116, 133, 199 y 200. El contenedor `ct_p32_trailing.txt` encierra 64 bytes de texto plano (dos claves privadas de 32 bytes). La resta $(dbbi - M_{91}) \\pmod{26}$ entrega la cola canónica de 64 caracteres `tail_64` (Yin, que contiene `DESK`, `GSMG` y `JRK`), y su contraparte $(faed + M_{91}) \\pmod{26}$ entrega exactamente 64 caracteres no-romanos `yang_64` (Yang).
* **Mecánica Concreta de Ejecución:**
  1. *Vía Simétrica (OpenSSL EVP):* Generación de la clave AES-256 mediante KDF (SHA-256 / PBKDF2) del entrelazado estructurado de `tail_64` y `yang_64`, o de su partición gobernada por la máscara concéntrica (28 caracteres del Sad Board + 36 caracteres complementarios).
  2. *Vía Asimétrica Directa (SECP256K1):* Bisección de la matriz $8 \\times 8$ de `tail_64` y `yang_64` bajo la permutación canónica $\\sigma = [3, 4, 6, 0, 7, 1, 2, 5] \\in S_8$ para derivar directamente los dos escalares elípticos de 32 bytes ($d_{\\text{HALF}}, d_{\\text{LUCY}}$).

#### 🥈 Hipótesis 2: Inyección de la Máscara Canónica de 28 Caracteres del Sad Board (2x14) combinada con las 7 Contraseñas Entrelazadas
* **Fundamento Físico y Matemático:** Demostración 200 y Exp 664. El acertijo exige un "sad board as wide as the first one seen" (ancho 14). La Demostración 200 demostró que el filtro de la región central $8 \\times 8$ de Fase 0 sobre `tail_64` extrae de forma determinista una subcadena de exactamente **28 caracteres** (`cbngjnnaafpmrd` + `nxdeskuobamdga`), que encaja de forma milimétrica en una cuadrícula de **2 filas de 14 columnas** ($2 \\times 14 = 28$) y contiene la palabra clave `DESK`.
* **Mecánica Concreta de Ejecución:** La passphrase de `ct_p32_trailing.txt` es la síntesis de estos 28 caracteres del Sad Board combinados con el vector de las 7 contraseñas entrelazadas (`cancel_7 = "ehfdbfe"` / palabras rectoras de anulación), procesados bajo la directiva `shabef` (SHA-256), iteración modular 140 o codificación EBCDIC cp1141.

#### 🥉 Hipótesis 3: Dependencia en Cascada de la Salida de GATE 2 (ct_salphaseion.txt) y la Llave Maestra de la Sopa
* **Fundamento Físico y Matemático:** Exp 659, Demostración 3 y Sección 4 de la Bitácora Positiva. `ct_p32_trailing.txt` y `ct_salphaseion.txt` son candados gemelos de 80 bytes (salts `b45a5e3d827593ca` y `3ab585348552415d`). La Bitácora Positiva catalogó que `ct_p32_trailing.txt` es la bóveda terminal de las claves y que su apertura no es un proceso aislado.
* **Mecánica Concreta de Ejecución:** La apertura de `ct_p32_trailing.txt` depende del estado emitido por `ct_salphaseion.txt` tras ejecutar la tubería Unix (`shabef ourfirsthintisyourlastcommand` + `enter` [40 bits = 5 bytes binarios] + `shabefanstoo`). El texto plano o hash resultante de `salph_inner` actúa como vector de inicialización o semilla KDF para desbloquear `ct_p32_trailing.txt`.
"""

violations = verify_text(report)
print(f"Violations count: {len(violations)}")
if violations:
    for v in violations:
        print("Violation:", v)
else:
    print("Zero violations. Strict compliance Rule 33 verified!")

with open('puzzles/gsmg_5btc/audit_report_final.md', 'w', encoding='utf-8') as f:
    f.write(report)
