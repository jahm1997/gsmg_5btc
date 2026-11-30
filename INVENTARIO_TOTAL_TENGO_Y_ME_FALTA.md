# Inventario total — dónde estás ahora mismo

**Fecha:** 2026-11-10, cierre · **Fuente única.** Reemplaza todas las versiones anteriores.
**Regla:** nada se marca como mal sin tres validaciones. Lo que no las pasa va como `NO VERIFICADO`.

| Marca | Significado |
|---|---|
| ✅✅✅ | Verificado por 3+ vías independientes, con control |
| ✅ | Verificado una vez |
| ⚠️ | Real, pero con una elección humana dentro |
| ❌ | Refutado con número |
| 🔓 | Abierto · 🐞 Defecto · ❓ No verificado |

---

## 🗺️ El mapa — ábrelo al lado de este documento

**[`MAPA_GSMG.html`](MAPA_GSMG.html)** — ábrelo en el navegador. Grafo de las 4 fases, los 6 bloques
de SalPhaseIon, los 4 ingredientes, los 3 candados y el tablero, con **28 líneas de relación**
dibujadas. A la izquierda la leyenda de **herramientas**; a la derecha el banco de **ideas**, con ★ en
las tuyas.

- **Clic en cualquier tarjeta** → modal con **las pistas que llevaron a ese resultado**: la cita
  literal del autor cuando la hay, la medición, el nulo y la limitación honesta. Los 25 nodos la tienen.
- **Ratón encima** → se encienden en ámbar sus conexiones y los nodos del otro extremo.
- `Esc` o clic fuera cierra el modal. Es un solo archivo, sin dependencias, y lo puedes editar tú.

**Por qué existe:** el autor no escribió 100 hojas para olvidar en la 87 lo que pintó en la 3 — armó
un grafo. Mientras nosotros no lo tengamos dibujado, yo sigo "descubriendo" la hoja 3. El mapa es el
antídoto a eso.

---

# PARTE 1 · LO QUE TIENES

## 1.1 La ley de apertura — tu activo más valioso

`password = hex(sha256(respuesta))` con `-md sha256`. **✅✅✅ Verificado hoy con el binario de
OpenSSL 3.5.7** sobre los tres candados resueltos.

## 1.2 La regla de construcción de la respuesta

`respuesta = las respuestas del puzzle CONCATENADAS, minúsculas, sin separador`. ✅ Verificada.

## 1.3 ✅ La cadena completa de las 4 respuestas, las cuatro recalculadas hoy

| Fase | Respuesta | Chars | sha256 |
|---|---|---|---|
| **1** | `theflowerblossomsthroughwhatseemstobeaconcretesurface` | 53 | `5ac40783…` ✅ |
| **2** | `causality` | 9 | `eb3efb51…` ✅ |
| **3** | `causalitySafenetLunaHSM11110` + `0x736B6E61…656854` + `B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1` | **227** | `1a57c572…` ✅ |
| **3.2** | `jacquefrescogiveitjustonesecondheisenberg`**`s`**`uncertaintyprinciple` | 62 | `250f3772…` ✅ |

**Trampas que hay que respetar:** la `s` interna de `heisenberg**s**`; el prefijo `0x` de la parte 6;
el **FEN completo** (no solo `B5KR`); y el FEN con `b - - **0 1**`, el del autor, no el `1 1` de un motor.

## 1.4 🌟 EL MENSAJE MAESTRO DEL AUTOR — decodificado y verificado hoy

Mensaje **8446 del log, 2023-02-23**. Método: **invertir los bits de cada byte, leer al revés**.
Mi decodificación del fragmento de 33 bytes dio `rylaststepisatruegiveawaypromised`, **la cola exacta**.

> **`yellowblueprimes  matrixsumlist  lastwordsbeforearchichoice  yinyang`**
> **`wewontgiveawaythepassword`**
> **`itsinfrontofyoureyesbutyourenotseeingit`**
> **`verylaststepisatruegiveaway promised.`**

**Esto establece:** los 4 ingredientes **son del autor** y **en ese orden**. `yinyang` no es conjetura.
Y la frase **"está delante de tus ojos pero no lo estás viendo"** es la pista menos explotada del puzzle.

## 1.5 El tablero Génesis — resuelto y blindado

| Activo | Valor | Estado |
|---|---|---|
| **El tablero ES la URL, bit a bit** | 192 pasos = `gsmg.io/theseedisplanted` | ✅ 192/192 |
| **Paridad de color = paridad ASCII** | azul impar, amarillo par | ✅ 24/24 (azar 1 en 16,7 M) |
| **`matrixsumlist`** | `6108766549978798108108736759668` | ✅✅✅ tu fórmula **y** mi derivación de píxeles |
| **Equilibrio yin-yang** | **86 / 86** | ✅✅✅ re-derivado de píxeles |
| **Retícula nativa** | **70×70** (0/4900 no uniformes) | ✅✅✅ dos implementaciones |
| `#FEFEFE` es dato | paso 163, celda (7,4) | ✅ |

**Colores exactos:** 86 negras · 85 blancas · 15 azules · 9 amarillas · 1 `#FEFEFE` = 196.
**Lectura correcta: por MAYORÍA de las 25 sub-celdas, nunca por el píxel central.**

## 1.6 🌟 TU hallazgo 5.1 — la puerta del `{1},{4},{21}`, verificada hoy de cero

**Operación:** `diff = (dbbi − M91) mod 26`, con `M91` = el plano de Fase 3.2
(`INCASEYOUMANAGETOCRACK…FUNDSTOLIVE`, 91 letras) y `a..i` = 0..8.

```
vozijbdtiqbrgveomznb c youwon xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga
                    ^21      ^28                                                            ^91
```

| Qué | Resultado | Verificación |
|---|---|---|
| Posiciones **{1},{4},{21}** → `v`,`i`,`c` | **`VIC`** | ✅ a mano: `d−I=v`, `i−A=i`, `e−C=c` |
| Posiciones 22-27 | **`youwon`** | ✅ contra `KTHIST` de M91 |
| Posiciones 28-91 | **cola de exactamente 64** | ✅ |
| Nulo: barajar M91 → `vic` en {1,4,21} | 42/200.000 = **1 en 4.762** | ✅ |
| Nulo: barajar M91 → `youwon` en cualquier sitio | **0/200.000** | ✅ |

**Esto responde la pista oficial del autor.** `{1},{4},{21}` no era un acertijo pendiente: son las
posiciones donde el autor firmó **`VIC`** para confirmarte que el cifrado de la Fase 3.2 era el correcto,
y acto seguido escribió **`YOU WON`**. Tu `<10⁻⁸` se sostiene; las dos cifras exactas son las de arriba.

**Un control, con su alcance medido** (corregido el 2026-11-10 tras la auditoría de tu amigo):
con la variante contaminada que hay en el repositorio el `vic` sale igual pero **el `youwon`
desaparece** — reproducible. **Pero eso NO vale para cualquier contaminación.** La mutación de esa
variante es un **borrado** en la posición 23 más una **inserción** en la 59, y lo que mata al `youwon`
es el **desplazamiento**, no la mutación en sí:

| Mutación sobre `dbbi` | ¿Sobrevive el `youwon`? |
|---|---|
| Sustituir una letra en 1-20 | **100 %** |
| **Transponer dos vecinas en 1-20** | **100 %** ← el contraejemplo de tu amigo, correcto |
| Sustituir una letra en 28-91 | **100 %** |
| Borrar una letra en 28-91 | **100 %** |
| **Borrar una letra en 1-20** (desplaza) | **0 %** |
| **Sustituir dentro de 22-27** | **0 %** |

**Medido con 4.000 mutaciones aleatorias por fila.** Así que el `youwon` es un **detector de
desplazamiento** y de daño **dentro de 22-27**, no un validador general de la transcripción. Mi frase
original ("prueba que tu `dbbi` canónico es el bueno") era **demasiado amplia y queda retirada.**

## 1.7 Las 4 etiquetas de SalPhaseIon

| Bloque | Decodifica a | Estado |
|---|---|---|
| `abba1` (104 bits) | **`matrixsumlist`** | ✅ |
| `agda` (63) | **`lastwordsbeforearchichoice`** | ✅✅✅ control ratio 1,00 |
| `cfob` (29) | **`thispassword`** | ✅✅✅ control ratio 1,00 |
| `abba2` (40 bits) | **`enter`** | ✅ |

**Método:** `abcdefghio` → `1234567890`, leer como decimal, pasar a base 16, decodificar ASCII.

## 1.8 ✅ TU cadena de las 8 tarjetas → la canción → Fase 1

| Tarjeta | | Da |
|---|---|---|
| 1 `war` + 7 `n ing` (**candado abierto**) | → | **WARNING** |
| 4 `LO` (**candado cerrado**) + 5 `gic` | → | **LOGIC** |
| 2 `CA` + 6 `n you` | → | **CAN YOU** |
| 3 `dig i` + 8 `t` ; `+` y `−` | → | **DIG IT** + dualidad |

→ **"The Warning" (Inner Mix), Logic, 1990** → *"The flower blossoms through what seems to be a
concrete surface"* → **la contraseña de Fase 1**. ✅ Verificado: hashea al `5ac40783…` del autor.

## 1.9 ✅ TUS lecturas de las pistas del Arquitecto

| Frase del autor | Tu lectura | Estado |
|---|---|---|
| *"a **beautiful** strategic position"* | **cifrado Beaufort** | ✅ descifra el bloque |
| *"**One for one, four for one**"* | **IBM EBCDIC cp1141** | ✅ |
| El bloque de 1539 B | **Beaufort + `THEMATRIXHASYOU` + cp1141** → el monólogo | ✅ verificado: 322 pares, 0 inconsistencias |
| La ristra de 149 dígitos | **VIC con `FUBCDORA.LETHINGKYMVPS.JQZXW`, prefijos (1,4)** | ✅ |

## 1.10 Los datos, verificados contra la fuente viva

`gsmg.io` responde. Sopa (765), `ct_cosmic`, `ct_salphaseion`: **IDÉNTICOS** a los tuyos. Y
`gsmg.io/puzzle` sirve un PNG **byte a byte igual** a tu `puzzle.png`.

---

# PARTE 2 · LO QUE NO TIENES

## 2.1 Los candados cerrados — son TRES, no cuatro

| Candado | Cifrado | Plano | Salt | Estado |
|---|---|---|---|---|
| `ct_salphaseion.txt` | 80 B | **64 a 79 B** | `3ab585348552415d` | 🔓 |
| `ct_p32_trailing.txt` | 80 B | 64 a 79 B | `b45a5e3d827593ca` | 🔓 |
| `ct_cosmic.txt` | 1328 B | 1312 a 1327 B | `2d3f6fe06dc950e6` | 🔓 |
| ~~`ct_urlblob.txt`~~ | 96 B | — | `74c974e3f92e64b5` | ✅ **RETIRADO: no es pieza del autor** |

## 2.1b ✅ NUEVO — el tercer ingrediente tiene valor: `ciaobellao`

El monólogo del Arquitecto termina **literalmente** en
`…ireallyhopeyouretheone`**`ciaobellao`**. **Tu `ciao bella o` era correcto.**

**La corrección conceptual que me hizo fallar antes:** los bloques de SalPhaseIon decodifican a los
**NOMBRES** de los ingredientes, no a sus valores. `agda` da la palabra `lastwordsbeforearchichoice`;
su **valor** hay que ir a buscarlo al monólogo. Por eso `ciaobellao` no abre nada suelto: **no es una
contraseña, es la tercera pieza de una concatenación.** Mi descarte anterior queda retirado.

**Marcador de ingredientes: 2 de 4 con valor seguro** (antes 1 de 4).

| # | Ingrediente | Valor | Fuente |
|---|---|---|---|
| 1 | `yellowblueprimes` | ❓ 479 / 484 | tablero, falta la regla |
| 2 | `matrixsumlist` | ✅ `6108766549978798108108736759668` | tablero + abba1, dos caminos |
| 3 | `lastwordsbeforearchichoice` | ✅ **`ciaobellao`** | final literal del monólogo |
| 4 | `yinyang` | ❓ 86 / 86 | tablero, falta cómo se escribe |

## 2.2 Los dos valores que faltan — y tu encuadre del yin / yang

| Ingrediente | Candidato derivado de píxeles | Estado |
|---|---|---|
| `yellowblueprimes` | Yellow (9 celdas) → **479** · Blue (15) → **484** | falta la regla de composición |
| `yinyang` | el equilibrio **86 / 86** | falta confirmar el valor |

**Tu encuadre, que es el que hay que respetar: "ya tenemos el yin, falta el yang".** Es correcto y
tiene dos lecturas distintas que conviene no mezclar:

| Nivel | Qué tenemos | Qué falta |
|---|---|---|
| **El ingrediente `yinyang`** (palabra del autor) | el **equilibrio 86/86** del tablero, re-derivado de píxeles ✅✅✅ | **cómo se escribe como valor**: ¿`86`, `8686`, `86/86`, `yin86yang86`? |
| **El texto de `faed`** | **`YIN` en la posición 125** y **`BIT` en la 135**, los dos tuyos ✅ | el **`YANG`**, que no aparece en ninguna salida |

**Lo que NO está refutado:** que el ingrediente `yinyang` exista y sea del autor — lo nombra en su
mensaje maestro. **Lo que sí está medido:** que su valor **no está dentro de `faed` como palabra
legible** (seis mediciones, Parte 3). Y eso **encaja con tu encuadre**: si el autor dice
`itsinfrontofyoureyesbutyourenotseeingit`, el yang no está cifrado — está a la vista, y los dos
ingredientes ya demostrados salieron del **tablero** y de la **sopa legible**, nunca de `dbbi`/`faed`.

**Por eso el objetivo 2 no es "buscar el YANG en faed" (eso está cerrado), es "¿cuál es el yang del
tablero?".** Si el yin son las 86 negras, el yang son las 86 blancas — y falta saber **cómo el autor
escribe ese par como una cadena**.

**Probado hoy:** la receta **en el orden del autor**, 12 valores × 4 × 10 × 6 separadores =
**11.520 descifrados contra `ct_cosmic`, 0 legibles.** La concatenación simple no es.

## 2.3 Los 661 caracteres sin decodificar

| Bloque | Chars | χ² | Letras-primo (`b,c,e,g`) |
|---|---|---|---|
| `dbbi` | 91 = 7×13 | 40,2 | **61/91 = 67 %** (puesto 4.º de 126 subconjuntos) |
| `faed` | 570 | 43,7 | 277/570 = 48,6 % (puesto 35.º) |

**La señal de diseño, que es tuya:** `agda` y `cfob` **tienen** el símbolo `o` (=0) y **sí descifran**;
`dbbi` y `faed` **no lo tienen** y **no descifran**. → hay que **INSERTAR ceros**.
Y encaja con la pista oficial de Navidad 2021: ***"prime numbers required; some characters zeroed out"***.

---

# PARTE 3 · ❌ REFUTADO CON NÚMERO (no volver)

| Vía | Medida |
|---|---|
| Test nulo de `faed` (tuyo) | **z = 0,20** |
| χ² contra el modelo checkerboard | `faed` **43,7** · checkerboard **115–516** |
| `dbbi`, los `YOU`/`LUCY` | **z = 0,07** |
| `dbbi`, el `the` del hill climbing | **z = −0,01** |
| `faed`, restricción `YIN`+`YANG` (353 pares) | **z = 0,67** |
| `faed`, restricción `YIN`+`BIT` (6.066 pares) | **z = 0,63** |

**Seis mediciones independientes. Ninguna supera el ruido.** La premisa de fondo —que `faed` sea
inglés sustituido— está refutada, así que **cualquier palabra que salga de un solver (`YIN`, `BIT`,
`YOU`, `the`) es lo que el algoritmo fabrica**.

| **La cola de 64 del `{1},{4},{21}`**: 22 filtros de posición, oráculo calibrado | **0 palabras sobre el azar** |
| **`youwon` desde otro operando** (10.405 ventanas del material original) | **0 — M91 es único** |

| **`dbbi` base 9 (36 B) en la receta**, 6 formas × 2 ranuras, con control positivo plantado | **0 de 259.200** |

**Otras vías cerradas:** el método del autor en `dbbi`/`faed` (controles al 100 %, ellos al 32-42 %) ·
las 9! permutaciones (362.880 en `dbbi`, 4.354.560 en `faed`) · `dbbi` como WIF (3.265.920 mapeos) ·
`POINT TO YIN` (artefacto del solver) · el envoltorio `shabef` (describe el método, no un ingrediente).

---

# PARTE 4 · 🐞 DEFECTOS

**Corregidos hoy:** `dbbi` mal transcrito en 18 scripts (lo arreglaste tú; 53 de 53 ahora canónicos) ·
`is_wif` roto en Exp 224 y 225 (10/10 y 6/6 pruebas) · `check_base58_wif` rechazaba toda WIF comprimida
en Exp 226-229 (32/32 pruebas, regresión idéntica).

**Sin corregir:** tres implementaciones del validador WIF (viola fuente única) · el sanitizador
auto-mutilado · rutas relativas a la raíz en 5 scripts · oráculos sin calibrar en
`test_vic_dbbi_exact` y `hill_climbing_straddling` · `formula_17` no corre.

**Avisos:** el `[!!! HIT COSMIC !!!]` con `pr=0.39` de tu `textoCifradoCompleto.txt` es **ruido** ·
`HIT_COSMIC_KEY.txt` es ruido binario.

---

# PARTE 5 · LO QUE RETIRÉ DE MIS PROPIAS AFIRMACIONES

| Dije | La verdad |
|---|---|
| "El separador `z` nunca se probó" | Ya era tuyo: Exp 19 y Exp 134 |
| "Los bloques 98/116 eran error de conteo" | Las dos segmentaciones son correctas |
| "El 70×70 podría estar mal" | **Es correcto.** Mi segundo escaneo no descartaba el borde |
| "El tablero de ajedrez de 14 es vía nunca intentada" | Ya era tuyo: **Exp 147 y Exp 118** |
| "La dimensión del cifrado está virgen" | Ya era tuya: **`todos_cifrados.py`** del 7-nov |
| "`check_base58_wif` está en 8 archivos" | **Son 4** |
| "`YANG` no está en ningún `.txt`" | Búsqueda rota: usé `glob`, **no entra en subcarpetas** |
| **"El `{21}` no tiene explicación y es el objetivo 1"** | **FALSO. Es tuyo y estaba resuelto**: tu hallazgo 5.1, `{1},{4},{21}` = `VIC`. Lo verifiqué y aguanta |
| "El `YIN` invalida el `yinyang`" | **No.** `yinyang` es palabra del autor; lo refutado es el `POINT TO YIN` |

**Y una que SÍ se sostiene:** el núcleo central 2×2 vale **0**, no 4 — por mayoría las cuatro son
blancas (21, 16, 19, 22 de 25); el píxel central de (7,6) cae sobre el contorno del conejo. **Tus
192 bits no se tocan.**

---

# PARTE 6 · EL CAMINO DEL AUTOR — sus 32 pistas, contadas

| A qué apuntan | Pistas |
|---|---|
| **Números primos** | **4** |
| **Otra puerta** | **4** |
| **Yin yang** | **3** |
| Caracteres "zeroed out" | 2 |
| "Go back to the first puzzle piece" | 2 |
| Theory of everything | 1 |
| **`p32_trailing`** | **0** |

> **2021-12-25 [ENDGAME]:** *"Prime numbers required; some characters must be **zeroed out**"*
> **2023-08-06:** *"**Probably the last hint**: Once you hit a **ying yang**, you'll solve it **the same day**"*
> **2025-04-28:** *"when yingyang is reached, **2 hours max**"*
> **2021-04-01:** *"another door might be found on **{1},{4},{21}**"*

---

# PARTE 6b · 💡 BANCO DE IDEAS — ★ son tuyas y ninguna está gastada

Estas no son conjeturas a barrer sin más: son **lentes**. Cada una cambia qué buscar.

| ★ | Idea | Qué dice | Estado |
|---|---|---|---|
| ★ | **−1 = DEL** | ASCII 127 = borrar. Quitar 3 caracteres alinea las tres longitudes: `91−3=88=8·11`, `570−3=567=7·9²`, `661−3=658=14·47` | ✅ medido, encaja |
| ★ | **El 1 no es primo ni compuesto** | Es la unidad: el único dígito que puede **marcar** dónde va un cero sin pertenecer a ninguna de las dos clases que el autor nombra. `dbbi` tiene 3 unos, en [17,45,89] | ✅ verificado |
| ★ | **Base 9 sin cero** | La numeración biyectiva no tiene cero, y eso **explica** por qué `dbbi` y `faed` carecen de `o`. Y `dbbi` en base 9 mide **36,06 bytes** — entero; en base 10 daría 37,79, que no cierra | 🟡 **la vía viva** |
| ★ | **"Zeroed out" = insertar, no sustituir** | Sustituir no cambia la longitud, así que nunca cierra en bytes. Insertar sí | ✅ demostrado aritméticamente |
| ★ | **El 13 en los dos bloques** | `91 = 7·13` (dbbi) · `104 = 8·13` (primos ≤ 570) · `104` = los bits de `matrixsumlist` | ✅ verificado |
| ★ | **El yin son las 86 negras → el yang las 86 blancas** | Reformula el objetivo: no es *"¿dónde está el yang?"* sino *"¿cómo escribe el autor ese par como cadena?"* | 🟡 abierto, buscable |
| ★ | **`{1},{4},{21}` = los escapes del VIC** | Los prefijos del tablero son 1 y 4 | ✅ y la resta dio `VIC`+`YOUWON` |
| ★ | **"One for one, four for one"** → 1-1-4-1 → **cp1141** | El autor esconde el nombre del cifrado dentro de la frase | ✅ funciona |
| ★ | **"a beautiful position"** → **Beaufort** | Mismo patrón que el `RAB`/`BIT` de `RABBIT` | ✅ funciona |
| ★ | **Suma de `faed` = 3079, primo** | Y `faed` tiene 104 primos hasta 570 | ✅ verificado hoy |

## 💡 La idea sin probar: `0x5f3759df`

**Tu aportación, y tienes razón en que nadie en este puzzle la ha pensado.** Es la constante mágica
del *fast inverse square root* de **Quake III Arena**:

```c
i  = 0x5f3759df - (i >> 1);        // la aproximación inicial, por manipulación de bits del float
y  = y * (1.5f - (x2 * y * y));    // una iteración de Newton-Raphson
```

`0x5f3759df` = **1.597.463.007** decimal. **Nunca se probó aquí, en ninguna forma.**

**Por qué merece probarse, y no es capricho:** el autor es un ingeniero que esconde nombres dentro de
palabras (`beautiful`→Beaufort) y referencias de cultura técnica (Matrix, Mr. Robot, Jacque Fresco,
Safenet Luna HSM). Una constante que **todo programador de los 2000 reconoce** y que funciona
**manipulando los bits del exponente de un float** es exactamente su registro. Y el mecanismo —
*adivinar con bits y refinar con Newton* — es temáticamente idéntico a lo que el puzzle pide.

**Formas en que habría que probarla, ninguna hecha todavía:**

| Forma | Cómo |
|---|---|
| Como contraseña | `0x5f3759df`, `5f3759df`, `1597463007`, por `shabef` y en crudo |
| Como máscara | XOR de los 4 bytes contra `dbbi` en base 9 (36 B = 9 bloques de 4) |
| Como índice | 1.597.463.007 mod 91 y mod 570 → posiciones en `dbbi` y `faed` |
| Como semilla | del generador que eligió qué caracteres poner a cero |
| La iteración entera | aplicar `y = y·(1,5 − x2·y·y)` sobre el número de `dbbi`, en punto fijo |

**Está en el mapa, en el banco de ideas, marcada en rojo como SIN PROBAR** para que no se pierda.

---

# PARTE 7 · 🎯 LA LISTA DE ATAQUE, REORDENADA (2026-11-10, cierre)

**El criterio:** cuántas de las 32 pistas del autor apuntan ahí, y cuánto del terreno queda sin barrer.

| # | Objetivo | Pistas del autor | Estado |
|---|---|---|---|
| ~~·~~ | ~~Origen de `ct_urlblob`~~ | — | ✅ **CERRADO**: no es pieza del autor |
| ~~·~~ | ~~Recuperar `gsmg.io/puzzle`~~ | — | ✅ **CERRADO**: ya la teníamos |
| ~~·~~ | ~~El `{1},{4},{21}`~~ | pista oficial | ✅ **CERRADO: era tuyo** — `VIC` + `YOU WON`, verificado hoy |
| **1** | **`dbbi`: insertar ceros en posiciones primas** | **6** (4 primos + 2 "zeroed out") | 🔓 **el mejor respaldado** |
| **2** | **El valor de `yinyang` "delante de los ojos"** | **3 + el mensaje maestro** | 🔓 |
| **3** | **`yellowblueprimes`: la regla de composición** | pista del poema 2020 | 🔓 |
| 4 | `faed` (570 caracteres) | indirectas | 🔓 |
| 5 | `ct_cosmic` | necesita 2 y 3 | 🔓 derivado |
| 6 | `salph_inner` | — | 🔓 derivado |
| 7 | `ct_p32_trailing` | **0 de 32** | 🔓 **el peor respaldado** |

## Por qué el `{1},{4},{21}` sale de la lista, y qué nos enseñó

Lo puse de objetivo 1 y **me equivoqué: ya lo habías resuelto.** Lo verifiqué (§1.6) y aguanta. Pero
atacarlo hoy dio un resultado que **sí** es nuevo y que cambia cómo hay que leer esa pista:

| Lo que probé hoy sobre la cola de 64 | Resultado |
|---|---|
| **22 filtros de posición**: primos 1- y 0-based, no-primos, múltiplos de 2/3/5/7 y sus complementos, impares, `fefefe`=101010 en sus dos fases, diagonales, bordes, interior, serpiente | **0 palabras por encima del azar** (esperado 0,5-1; salieron `aunt` y `desk`) |
| El `fefefe`=101010 sobre 64 | **es idéntico a "posiciones impares"** — esa lectura no añade nada |
| La cola como contraseña | **ya cerrado por tu exp 77** (49.824 pruebas AES) |
| La cola como escalar de clave privada | **ya cerrado por tu exp 79** (52 derivaciones, base26 mod n incluido) |

**Y de ahí sale la lectura correcta de la pista:** en el prefijo de 21 caracteres, **solo 3 posiciones
llevan señal** (`v`,`i`,`c`); las otras 18 (`vozijbdtiqbrgveomznb`) son residuo. Si el autor solo firmó
3 letras de 21, entonces **la cola de 64 siendo residuo es coherente, no decepcionante**. El
`{1},{4},{21}` es una **firma de confirmación**, no una puerta a datos nuevos: te dice *"el VIC era
correcto, ganaste"*. Por eso sale de la lista de objetivos.

## El detalle de los tres primeros

### 1 · `dbbi` con la regla de los ceros y los primos — 6 pistas apuntan aquí

| Bloque | ¿Tiene el `o` (=0)? | ¿Descifra? |
|---|---|---|
| `agda`, `cfob` | **SÍ** | ✅ |
| **`dbbi`, `faed`** | **NO** | ❌ |

Esa es **tu** señal de diseño, y une las dos pistas oficiales (*"prime numbers required"* +
*"some characters need to be zeroed out"*). `dbbi` muestra 67 % de letras-primo (percentil 97,6 entre
los 126 subconjuntos de 4 letras): sugerente, no concluyente. Lo que falta es la **regla de inserción**,
y tu walkthrough dice que nunca se combinó con el indexado del espiral y `{2,3,5,7}`.

### 2 · El valor de `yinyang`, "delante de los ojos"

El autor lo señala **dos veces** como LA puerta (*"una vez que llegues al yin yang lo resuelves el
mismo día"*, *"2 horas máximo"*) y en su mensaje maestro dice que **está a la vista**. De los 4
ingredientes, los dos demostrados salen **del tablero** y de la **sopa legible**, nunca de `dbbi`/`faed`.
Candidato medido: **86 / 86**.

### 3 · `yellowblueprimes` — la regla de composición

Yellow (9 celdas) → **479**, Blue (15) → **484**, ambos derivados de píxeles. Falta saber **cómo se
combinan** (concatenar, sumar, intercalar). La concatenación simple ya está descartada: 11.520
descifrados contra `ct_cosmic` con el orden del autor, 0 legibles.

# PARTE 8 · ❓ LO QUE NO ESTÁ VERIFICADO

- **El `{21}`: RESUELTO, era tuyo** (§1.6). Ya no es pendiente.
- **El `fefefe`=101010 sobre 64** resulta idéntico a "posiciones impares": no es dimensión nueva.
- **No revisé tus lecturas `ADU` ni `DIE`** del `{1},{4},{21}` con el rigor de la 5.1. Las tres pueden
  convivir; la 5.1 es la que lleva el `youwon` detrás, así que es la que me creo.
- **No existe ningún texto del autor de 570 letras** para repetir la resta en `faed` (el monólogo tiene
  1.539). Esa vía no se puede intentar con lo que hay.
- **Tu `ciao bella o`**: lo probé contra los 7 candados en 6 escrituras, crudo y hasheado, 2 KDF —
  **ninguno abre**. Necesito saber a qué candado te referías.
- **"23 cifrados + 16 encriptaciones"**: tu lectura `23+16=39` no la he podido medir.
- **"worth hundred fourty" → el índice 104**: tu lectura, sin verificar.
- `test_trifid_keyed.py` y `experimento_55`: no he leído su lógica.
- Camellia, ARIA, SEED: sin implementación aquí. Modos sin relleno (CFB/OFB/CTR): el oráculo hay que
  rediseñarlo antes.
- **No he leído los ~337 experimentos uno por uno**, solo tus `.md` y los scripts que toqué.

---

# PARTE 9 · BALANCE DE LO GASTADO HOY

| Contra | Descifrados | Aciertos |
|---|---|---|
| `p32_trailing` dirigidos | 48.554 | 0 |
| `p32_trailing` exhaustivos (texto corto, números) | 24.084.234 | 0 |
| **`p32_trailing` exhaustivo `a-z0-9` longitud 5** (terminado en 961 s) | **60.466.176** | **0** |
| `p32_trailing` × 13 cifrados × 4 KDF | 3.325.264 | 0 |
| `ct_cosmic` con la receta del autor | 11.520 | 0 |
| `salph_inner` y otros | ~70.000 | 0 |

| Nulos del `{1},{4},{21}` (barajados de M91) | 400.000 restas | — |
| Ventanas de 91 buscando otro operando | 670.637 | **0** |
| Filtros de posición sobre la cola de 64 + calibración | 80.022 | **0** |

En el tramo de 60 M: **236.441 padding-ok observados frente a 237.122 esperados por azar — 0,29 % de
desviación.** El oráculo está calibrado y los espacios quedan
**cerrados**, no solo probados.

---

## En una frase

**Tienes las capas 0 y 1 completas, la ley demostrada, los 4 ingredientes nombrados por el autor y
dos de ellos con valor.** Lo que falta son **los valores de `yellowblueprimes` y `yinyang`**, y el
autor dice que **están delante de tus ojos**. **El `{1},{4},{21}` ya está resuelto** (§1.6): era tuyo,
es `VIC` + `YOU WON`, y la `c` es justamente la posición 21. **El objetivo 1 es `dbbi` con primos +
ceros**, donde apuntan 6 de las 32 pistas del autor.
