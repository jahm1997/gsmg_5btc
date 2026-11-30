# Auditoría de `salph_inner` — inventario de fallos y terreno nuevo

**Fecha:** 2026-11-10 · **Alcance:** todo lo probado contra `ct_salphaseion.txt` (96 B = `Salted__` + salt `3ab585348552415d` + 80 B cifrados)

---

## 0. Lo que verifiqué hoy con código, no de memoria

### 0.1 La ley canónica del puzzle queda DEMOSTRADA (ya no es heurística)

Hasta hoy "shabef" era una regla que creíamos. La corrí contra los candados **ya resueltos** y reprodujo el texto plano:

| Blob | `md` del KDF | password que entra a OpenSSL | preimagen |
|---|---|---|---|
| `ct_phase2` | `sha256` | `eb3efb51…e5bf` | `sha256("causality")` |
| `ct_phase3` | `sha256` | `1a57c572…30d5` | (preimagen no localizada aún en el repo) |
| `ct_phase32` | `sha256` | `250f3772…ce4c` | `sha256("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple")` |

**Ley:** `password_openssl = hex(sha256(respuesta_en_texto))` **y** `-md sha256`. Nunca la frase cruda, nunca MD5.

Esto convierte el oráculo en un instrumento calibrado: a partir de ahora un "0 hits" significa algo.

### 0.2 Barrido nuevo y limpio contra `salph_inner`

Extraje **37.580 cadenas distintas** de todo el árbol (`.py`, `.md`, `.txt`, `formulas/`) en 4 normalizaciones, probadas en 3 formas de password × 2 KDF = **225.480 descifrados**.

- Padding PKCS#7 válido: **859** → 1/262, exactamente el azar esperado (1/256). El oráculo está sano.
- Texto legible: **0**.

**Conclusión:** la contraseña de `salph_inner` **no es ninguna cadena que ya esté escrita en este repositorio**. Eso cierra de golpe toda la familia "probemos otra palabra que ya habíamos anotado".

### 0.3 Dos defectos en el instrumental

1. **`descifrar_salphaseion.py` tiene el KDF roto.** La línea `prev = h.copy(); prev.update(prev.digest())` hace que el segundo bloque de EVP_BytesToKey se derive de una constante en vez de `D₁`. Con `md5` la clave está mal de los bytes 16 en adelante (nunca abriría nada); con `sha256` el IV está mal, los primeros 16 bytes del plano salen basura y el filtro `ratio > 0.85` descartaría un acierto real. **Todo lo que ese script dio por descartado está sin probar.** Es el único archivo afectado — los otros 353 scripts con KDF implementan EVP correctamente (verificado).

2. **El plano NO mide "64 bytes exactos".** 80 B cifrados con PKCS#7 admiten cualquier plano de **64 a 79 bytes**. La identidad "64 B = dos claves privadas de 32 B / *half and better half*" es una hipótesis elegante, no un hecho medido. Igual para `p32_trailing`.

### 0.4 ⚠️ `POINT TO YIN` es muy probablemente un artefacto del propio solver

`solver_faed_simulated_annealing.py` entrena su modelo de lenguaje con los `.md` del proyecto **más una lista `PUZZLE_KEYWORDS` repetida 50 veces**, y esa lista contiene literalmente `"POINT TO YIN"`, `"BIT HERE REVERSE"`, `"YIN AND YANG"`, `"COSMIC DUALITY"`.

El hill-climbing fue **premiado por producir exactamente esas frases**. Además, la salida cruda en los tokens 119..127 no dice `POINT TO YIN`: dice **`POITO YIN`**, y las letras que faltan se insertaron a mano al leerlo.

Esto pesa porque `POINT TO YIN` es hoy la **Prioridad 2** de `ESTADO_REAL_SALPHASEION.md` y la justificación entera del puntero 82 / `#FEFEFE`. Si es circular, los Exp 121–128 están construidos sobre arena.

**Test nulo ejecutado hoy — RESULTADO: `POINT TO YIN` ESTÁ MUERTO.**

Mismo hill-climbing, corpus inglés limpio (monólogo del Arquitecto + BIP-39, **sin** keywords del puzzle), presupuesto idéntico, sobre `faed` real contra 6 barajados aleatorios de sus propios tokens:

| Serie | Score | Fragmento en los tokens 119..145 |
|---|---|---|
| **`faed` REAL** | **−1567.8** | `DUTELRNARKDNTZCGRTLICNAPIZNASE` |
| barajado 0 | −1558.9 | `DGETULAEAGEATNBAHYTUBESELLSUAN` |
| barajado 1 | −1585.6 | `OKNDEERLDSTOUIKABSODSTNTIOESON` |
| barajado 2 | −1585.1 | `IPAOZOOKINGRXTPINRITYPPITIOINR` |
| barajado 3 | −1540.6 | `UETURVOIDESENIRXURNEGGLMTURNUU` |
| barajado 4 | −1567.6 | `TLDIRNREWAOREOAZNTAEIEYARTAOBY` |
| barajado 5 | −1589.8 | `GOAIROMPENNPIEOXOEHRXATOGRIONI` |

Nulo: media −1571.3, sd 17.5 → **z(real) = 0.20**. Dos barajados puntúan *mejor* que el texto real, y producen fragmentos igual de "ingleses" (`TURNS`, `BESELL`, `IONING`, `RITY`).

**Veredicto:** bajo la hipótesis VIC monoalfabética sobre la tokenización `g`/`i`, `faed` es **indistinguible del ruido**. `POINT TO YIN`, `BIT HERE REVERSE`, `KNOW HINT`, `FOUR THEM` y `NOTE B` son productos del solver, no del autor.
*Límite honesto del test:* falsa esa hipótesis concreta, no prueba que `faed` no diga nada bajo otro esquema.

---

## 1. Inventario de fallos contra `salph_inner`, por familia

Escala histórica declarada: **>2.510.000** descifrados AES en el libro, **~33,5 M** combinaciones en los registros acumulados, 190 menciones de `salph_inner`. Resultado uniforme: **0 hits**.

| # | Familia | Qué se probó | Experimentos | Veredicto |
|---|---|---|---|---|
| F1 | **Biográfica / humana** | Nombres neerlandeses, Lucy, *wederhelft*, aniversarios, jerga psicodélica, mascotas, GSMG corporativo | 35, 36, 46, 51, 57, 63, 64, 68, 71, 84, 87, 138, 157, 175, 208 | **CERRADA.** El propio autor la desmiente: *"it's in front of your eyes"* ≠ dato privado |
| F2 | **Typos del Arquitecto** | `WAISTING`/`PRICES`/`THROPHIES`/`FOURTY`/`CIAOBELLAO` → letras `U,I,C,H,O`, índices 21,9,3,8,15, frases con typo literal, `s+alpha+seion` | 85, 86, 87 | **CERRADA como password directo.** Los typos son reales; no son la llave |
| F3 | **Geometría / Ulam / colores** | `8k+7`, 24 celdas, equilibrio 86/86, `#FEFEFE` (7,4), espirales, Morse, línea roja `#ED1C24` | 6b, 7, 8, 9, 10, 19, 37–40, 69, 70, 163–167, 185, 196, 203, 205 | **CERRADA como fuente de password.** Sirvió para `theseedisplanted` (Fase 0), no para los candados finales |
| F4 | **`VIC YOU WON` / cola de 64** | `(DBBI−M91) mod 26`, `tail_64` en 8×8, Base26, escalares secp256k1, Vigenère/Beaufort/César sobre la cola, borrado de {1,4,21} | 5, 23, 27, 77, 79, 80 | **El hallazgo es real; su uso como llave está CERRADO.** `tail_64` es ciphertext intermedio |
| F5 | **Matriz 10×11 / 11×11 base 9** | Base 9 (a=0 y a=1), pares con offset ASCII, Bacon 5 bits, lectura por columnas/espiral, 121 primos de 661 | 47, 85, 89 | **CERRADA** |
| F6 | **Operadores de la receta** | Separadores, doble SHA, XOR de digests, HMAC encadenado, inversiones Yin-Yang | 15, 16, 49, 83, 88 | **CERRADA — con lección fuerte:** el autor jamás usó operadores exóticos. Siempre concatenación plana en minúsculas |
| F7 | **Pistas locales de la sopa** | `thispassword`, `enter`, `ourfirsthintisyourlastcommand`, `shabef anstoo`, `salvation`, `salphaseion`, `matrixsumlist` y sus hashes | 12, 13, 18, 43, 60, 61, 74, 81, 131–134, 145, 151, 153, 178 | **CERRADA** |
| F8 | **Cadena histórica canónica** | Encadenado Fases 1→3.2; 98.616 y 131.216 descifrados; `shabef our first hint…` + `anstoo` | 122, 127 | **CERRADA** |
| F9 | **`POINT TO YIN` / puntero 82** | Puntero 82/45/69/26, `#FEFEFE`, celdas 104 y 64, resta 104−64=40 | 121, 123, 126, 128, 133 | **CERRADA POR CIRCULARIDAD (§0.4).** La directriz no existe: z=0.20 contra el nulo. Los Exp 121–128 perseguían un fantasma |
| F10 | **Involución H8 / reverse bits** | H8 sobre frases terminales, directrices de `faed`, etiquetas; firma `"jb"` | 125, 194, 199 | **CERRADA.** El libro ya trae fe de erratas sobre la firma `jb` |
| F11 | **Dualidad / mitades** | Mitades desacopladas de los 80 B, encadenamiento CBC, doble clave, hex de 64 B | 158, 223 | **CERRADA**, pero ojo: la premisa "plano = 64 B" es falsa (§0.3) |
| F12 | **Inyección directa sin KDF** | Key (32 B) + IV (16 B) crudos, 48 bytes directos | 141 | **CERRADA** |
| F13 | **Estructura de `dbbi`** | 13×7 y 7×13, cruz de 127, φ(91)=72, diagonal 8k+7, sustitución monoalfabética sobre 84 tokens, Polybius/Bifid, hex con `g,h,i`→0 | 135, 138–140, 143, 144, 147–149, 190, 219, 220 | **CERRADA como password.** La estructura es real; no produce la llave |
| F14 | **Temática / cultural** | Salvation, Matrix, pasaporte de Neo, ajedrez, Decentraland, libro *Cosmic Duality*, Jastrow pato/conejo, halvings | 146, 157–162, 169, 170, 175, 179, 193, 218 | **CERRADA** |
| F15 | **Bypass de AES** | Chequeo directo de escalares secp256k1 contra las direcciones on-chain | 211 | **CERRADA — y es resultado importante:** las direcciones del premio **no** derivan de una frase de 64 caracteres |
| F16 | **Supuestos del arnés** | `-nopad`, PBKDF2, post-transformaciones | 202 | **CERRADA.** Sirve de control: el formato es OpenSSL clásico, no PBKDF2 |

---

## 2. Lo que queda realmente en pie

1. **Tres de los cuatro ingredientes cósmicos están firmes** (`matrixsumlist`, `lastwordsbeforearchichoice`, `yellowblueprimes`). `yinyang` sigue siendo el plano de `salph_inner`.
2. **`ct_urlblob.txt` (96 B cifrados) sigue cerrado y recibe mucha menos atención** que `salph_inner`. En mi barrido de hoy también dio 0, pero su espacio de hipótesis está mucho menos agotado.
3. La frase del autor acota el espacio de forma dura: *"we won't give away the password, it's in front of your eyes but you're not seeing it"* + *"very last step is a true give away"*. Describe **algo visible**, no algo calculado.

---

## 3. Terreno nuevo — tres frentes, cada uno con criterio de falsación

### Frente A — Reparar y re-correr lo que el bug invalidó *(barato, obligatorio)*

**EJECUTADO HOY.** Relancé el espacio completo de `descifrar_salphaseion.py` con EVP correcto: 32 contraseñas × 2 KDF = 64 descifrados. Resultado: **1 padding válido por azar, 0 textos legibles**. Ahora sí está cerrado de verdad.

### Frente B — Matar o confirmar `POINT TO YIN` *(decisivo)*

**EJECUTADO HOY: muerto** (§0.4, z=0.20). Consecuencias inmediatas:

- Los Exp 121–128 no son "probado y fallido": son "perseguimos una frase que había fabricado nuestro propio solver".
- Las Prioridades 1 y 2 de `ESTADO_REAL_SALPHASEION.md` hay que reescribirlas: la Prioridad 1 es "afinar la transcripción VIC de `faed`" y acabamos de medir que ahí no hay señal.

Lo que queda por hacer en este frente: rehacer `faed` **sin** modelo de lenguaje, solo con restricciones duras (prefijo libre del straddling board, frecuencias, longitudes). Si `faed` esconde un mensaje, debe sobrevivir sin que le soplemos la respuesta. Y probar explícitamente la hipótesis contraria: que `faed` **no** sea texto, sino datos (una máscara, una lista de índices, un flujo de bytes).

### Frente C — La fuente, no la sopa *(el terreno de verdad sin tocar)*

`theseedisplanted.html` en este repo mide **856 bytes** y **no contiene la sopa de SalPhaseIon**. Es decir: `dbbi`, `faed`, `abba1`, `cfob`, `agda` y el propio `ct_salphaseion.txt` entraron aquí **transcritos**, no extraídos de la fuente original.

Dos preguntas baratas que nadie se ha hecho:

- **¿La transcripción es correcta?** Un solo carácter mal en los 128 de base64 hace `salph_inner` *matemáticamente imposible* de abrir, para siempre. Hay que re-derivar el blob desde el artefacto original y comparar byte a byte.
- **¿Qué más había alrededor?** Ese HTML sí trae algo sin explotar: los 8 nombres de imagen —`black_banking - war`, `blue_ca`, `blue_dig_i`, `blue_lock_lo`, `red_crypto_gic`, `red_n_you`, `red_open_lock_n_ing`, `red_t`— y el formulario oculto a `/phase1verification`. Los fragmentos están **partidos por color**, azul y rojo: exactamente la dualidad que el puzzle repite. Reensamblar esa frase por color es, literalmente, *"it's in front of your eyes"*.

**Falsación de C:** si el blob re-derivado coincide byte a byte con el que tenemos, muere la hipótesis de transcripción y queda solo el reensamblado por color.

---

## 4. Lo que NO hay que volver a hacer

- Probar más strings sueltos que ya estén escritos en este repositorio (§0.2 lo cierra con número).
- Probar operadores criptográficos exóticos sobre la receta de 4 partes (F6).
- Buscar datos biográficos del autor (F1).
- Añadir frases del puzzle al corpus de un solver y después leer esas frases en su salida (§0.4).
