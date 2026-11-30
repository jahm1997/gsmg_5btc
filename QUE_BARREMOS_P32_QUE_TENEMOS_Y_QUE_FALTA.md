# `ct_p32_trailing` — qué estamos barriendo, qué tenemos y qué falta

**Fecha:** 2026-11-10 · Listado exacto, regenerado desde el código que se ejecutó, no de memoria.
El volcado completo de candidatos está en **`CANDIDATOS_P32_TRAILING.txt`**.

---

# PARTE A · EL OBJETIVO Y CÓMO SE MIDE UN ACIERTO

| | |
|---|---|
| Archivo | `ct_p32_trailing.txt` |
| Salt | `b45a5e3d827593ca` |
| Cifrado | **80 bytes** = 5 bloques AES |
| Plano posible | **64 a 79 bytes** |
| Dónde vive | Al final del plano **ya descifrado** de la Fase 3.2 |

## El oráculo (4 criterios, con control positivo pasando)

| Criterio | Qué exige | Falso positivo |
|---|---|---|
| **A** | `padding == 16` **y** plano de 64 B **y** las dos mitades son claves secp256k1 válidas (`0 < k < n`) | ≈ 3·10⁻³⁹ |
| **B** | Plano de 64 caracteres hexadecimales | ≈ 0 |
| **C** | WIF: base58 + `0x80` + marca comprimida + checksum sha256d | 1 en 2³² |
| **D** | Todo ASCII imprimible | ~1 en 255 por el padding |

**Por qué importa el criterio A:** el mensaje justo antes del candado dice *"the private **keys** belong
to half and better half"*. **Dos claves crudas de 32 B = 64 B exactos.** Eso no es texto legible, así
que los barridos que solo exigían legibilidad habrían descartado la contraseña correcta.

## Las formas y los KDF

Cada candidato se prueba en **4 formas** × **2 KDF** = 8 descifrados:

```
1. cruda                                    KDF: OpenSSL EVP md5
2. hex(sha256(texto))   ← la ley del autor  KDF: OpenSSL EVP sha256
3. sha256(texto) binario
4. hex(sha256(hex(sha256(texto))))
```

---

# PARTE B · LO QUE YA SE BARRIÓ (hoy)

| Tanda | Qué contiene | Candidatos | Descifrados | Aciertos |
|---|---|---|---|---|
| 1 | Derivados de la Fase 3.2: el mensaje VIC en 5 normalizaciones, la ristra de dígitos, el verso, el alfabeto, `halfandbetterhalf`, `sadboard`, `oneforonefourforone`, y sus cruces | 65 | 520 | **0** |
| 2 | **Diccionario**: BIP39 completo (2.048) + todo el vocabulario del walkthrough | 4.676 | 37.408 | **0** |
| 3 | Frases **escritas en el tablero VIC del autor** (codificadas a dígitos con el codificador validado) | 145 | 1.160 | **0** |
| 4 | Frases del **monólogo del Arquitecto**: `ciaobellao`, `theone`, 23/16/7, `hundredfourty`, `returntothesourcecodes`, `reinsertingtheprimebasics`, el monólogo entero | 103 | 824 | **0** |
| 5 | **La regla del autor**: 23 piezas + todos los pares ordenados + los tripletes del núcleo | 1.033 | 6.198 | **0** |
| | **TOTAL HOY** | | **46.110** | **0** |

## Y lo que TUS experimentos ya cubrieron

Tu libro registra **97 menciones** de `p32_trailing`, entre ellas:

| Exp | Qué probó | Cantidad |
|---|---|---|
| 131 | `THEMATRIXHASYOU` en todas sus capitalizaciones, las frases críticas del monólogo, el mensaje VIC, **y todos los bloques de 64 caracteres del discurso del Arquitecto** | 77 candidatos |
| 132 | `HASHTHETEXT` + primera pista + `anstoo`, el poema de 2020, las respuestas de todas las fases | 229 candidatos |
| 133 | El patrón de concatenación de fases sobre los tokens de SalPhaseIon y `dbbi` | — |
| (varios) | Tandas de 31.296 y 19.404 descifrados contra los 4 oráculos | — |
| (registro) | Un diccionario de **~370.000 palabras**, literal y como `sha256hex` | — |

**El espacio de frases derivables de la Fase 3.2 está peinado.**

---

# PARTE C · LO QUE TENEMOS VERIFICADO

## La ley de apertura

`password = hex(sha256(respuesta))` con `-md sha256`. **Verificada hoy con el binario de OpenSSL 3.5.7**
sobre los tres candados resueltos.

## La regla de construcción de la respuesta

**`respuesta = las respuestas del puzzle concatenadas, sin separador`.** Está en tu walkthrough
(líneas 1087 y 1094) y la verifiqué.

## ✅ La cadena completa de respuestas — las cuatro, verificadas hoy

| Fase | Respuesta | Chars | sha256 |
|---|---|---|---|
| **1** | `theflowerblossomsthroughwhatseemstobeaconcretesurface` | 53 | `5ac40783…` ✅ |
| **2** | `causality` | 9 | `eb3efb51…` ✅ |
| **3** | `causalitySafenetLunaHSM11110` + `0x736B6E61…656854` + `B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1` | **227** | `1a57c572…` ✅ |
| **3.2** | `jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple` | 62 | `250f3772…` ✅ |

**Las cuatro recalculadas por mí y las cuatro coinciden con la clave real de su candado.**

> **Trampas documentadas en tu walkthrough que hay que respetar:**
> - Fase 3.2: `heisenberg**s**uncertaintyprinciple` — **con la `s` interna** (línea 1183)
> - Fase 3, parte 6: **conservar el prefijo `0x`**
> - Fase 3, parte 7: el **FEN completo**, no solo `B5KR` (línea 1071)
> - Fase 3, el FEN: `… b - - **0 1**`, el del autor, no el `1 1` que genera un motor (línea 995)

*(Dato de color: la parte 6 al revés es `The Times 03/Jan/2009 Chancellor on brink of second bailout for banks` — el titular del bloque génesis.)*

---

# PARTE D · ❌ LO QUE FALTA

## D.1 · La respuesta completa de la Fase 3 — **NUNCA la he probado**

**Este es el hueco concreto y accionable.** La cadena de 227 caracteres la acabo de construir y
verificar hoy; **no entró en ninguna de mis 5 tandas**. Lo que falta probar:

- La cadena de 227 caracteres sola
- **La cadena completa de las 4 respuestas concatenadas**, en orden
- Las 4 concatenadas en otros órdenes y subconjuntos
- Cada una encadenada con las piezas de la Fase 3.2

**Esto sí tiene fundamento:** es exactamente la regla del autor aplicada un escalón más allá.

## D.2 · El tablero de 14 de ancho — **conjetura, falta especificarla**

> *"on a sad board but as wide as the first one seen"*

**Falta decidir, con una razón documental para cada cosa:**

| Qué falta fijar | Opciones |
|---|---|
| ¿Cuál es "el primero que se vio"? | El tablero **Génesis** (14 de ancho) **o** el tablero de ajedrez del **FEN de la Fase 3** (8 de ancho) |
| ¿Qué piezas y dónde? | El verso nombra rey y reina; `fubcd`/`thingky`/`mvps` ya se consumen como alfabeto |
| ¿Qué cadena sale? | ¿Un FEN? ¿Coordenadas? ¿Una lista de casillas? |
| ¿Cómo se mide un acierto? | El oráculo ya está; lo que falta es la cadena |

**Sin esos cuatro puntos fijados, es un barrido a ciegas.** No lo lanzo.

## D.3 · Valores **calculados**, no frases

Todos los barridos han probado **texto**. Ninguno ha probado un **número calculado** (como
`matrixsumlist`, que es un valor derivado de los píxeles, no una palabra). **Falta decidir qué
número se calcularía y de qué dato.**

## D.4 · Los números 23 / 16 / 7 del monólogo

> *"select from over **twenty three ciphers**, **sixteen encryptions** and or **seven intertwined passwords**"*

Se han probado como **texto** (`twentythree`, `sixteenencryptions`…). **No se ha entendido qué
enumeran.** Si son un espacio de selección real (23 cifrados × 16 encriptaciones × 7 contraseñas),
eso es una estructura, no una frase — y habría que saber **cuáles son esos 23, 16 y 7**.

## D.5 · Huecos de verificación

| Hueco | Estado |
|---|---|
| El diccionario de **~370.000 palabras** con el oráculo nuevo | No está en el repo; yo usé 4.676 |
| La lista exacta de los **288 candidatos** del registro histórico | El libro no los enumera |
| `hj_content_matrix.js` | **No lo he leído.** Ahí está el espiral exacto |

---

# PARTE E · RECOMENDACIÓN

**Lo único con fundamento para lanzar ya es D.1**: la cadena completa de respuestas verificadas,
que es la regla del autor aplicada un paso más. Es barato y está justificado.

**D.2, D.3 y D.4 no se tocan hasta tener la construcción definida.** Lanzar barridos sin eso es
gastar sin probabilidad, y ya hemos gastado 46.110 descifrados hoy para llegar a cero.
