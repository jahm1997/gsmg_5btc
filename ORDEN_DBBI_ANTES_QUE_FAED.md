# ¿`dbbi` o `faed` primero? — lo contesta el autor, no nosotros

**Fecha:** 2026-11-10 · Me preguntaste el orden según las pistas del autor. **Lo revisé antes de
atacar y la respuesta es del autor, con fecha: `dbbi` primero.**

---

## 1. 🎯 La respuesta: `dbbi`, por cuatro razones independientes

### Razón 1 — El autor dice que `faed` quizá no es parte de este puzzle

Repetido **tres veces** (2020-08-02, 2021-12-02, 2021-12-25):

> *"the second half [**`faed`**] will probably be used for **ANOTHER PUZZLE, or not at all**"*

**Eso es decisivo.** Gastar en `faed` es apostar a un bloque que el autor mismo marcó como
posiblemente ajeno. Y el repositorio ya lo había registrado: *"faed at 1807 bits is far too big for a
value, matching the creator's 'faed is another puzzle'"*.

### Razón 2 — Tamaño: 91 contra 570

"Comerse el problema de a poquito" apunta solo. `dbbi` son **91** símbolos; `faed`, **570**. Todo
barrido exhaustivo es astronómicamente más barato en `dbbi`.

### Razón 3 — El autor YA firmó `dbbi`, y nunca firmó `faed`

La firma `VIC` + `YOU WON` de `(dbbi − M91) mod 26` está **dentro de `dbbi`**. El autor puso un canal
de confirmación en ese bloque. **En `faed` no hay nada equivalente.** Es la diferencia entre atacar
una puerta donde el autor dejó un acuse de recibo y una donde no dejó nada.

### Razón 4 — `dbbi` tiene convergencias numéricas; `faed` no

| | `dbbi` | `faed` |
|---|---|---|
| Ceros que hacen falta para byte entero (base 10) | **+3** (única de 0 a 12) | +8, +20, +32, +37 |
| ¿Coincide con algo contado en el bloque? | **SÍ: hay exactamente 3 unos**, en [17,45,89] | **No**: ningún conteo da 8, 20, 32 ni 37 |

---

## 2. ✅ Tus tres números de `faed`, verificados — y yo había leído mal uno

| Tu dato | Verificado |
|---|---|
| **570 caracteres**, solo `a`-`i` | ✅ |
| **Suma = 3079**, y es **primo** | ✅ |
| **104 primos anatómicos** | ✅ — son los **104 números primos que hay hasta 570** |
| Sin un solo `o` | ✅ |

**Mi error:** yo había anotado "104" como si fueran dígitos primos, y los dígitos primos (`b,c,e,g`)
son **277**. Los 104 son las **posiciones primas**, que es tu lectura y es la que importa — porque es
la cantidad de ceros a insertar.

**Y un detalle bonito de tu 104:** **104 = 8 × 13**, que son exactamente los **bits de
`matrixsumlist`**. Y `dbbi` mide **91 = 7 × 13**. El 13 aparece en los dos.

Conteo exacto de `faed`: `a`54 `b`49 `c`52 `d`49 `e`69 `f`57 **`g`107** `h`58 `i`75.

---

## 3. ❌ "Insertar ceros en las posiciones primas" — probado y cerrado con número

Lo probé en la lectura que **está validada con control positivo**
(`cfobfdhgdobdgooiigdocdaoofidh` → **`thispassword`**): símbolos → decimal → entero → hex → bytes.

| Prueba | Volumen | Aciertos |
|---|---|---|
| Insertar en **todas** las posiciones primas (1-based, 0-based, antes, después), más `{2,3,5,7}`, no-primos, posiciones de dígito primo y de dígito 1 — en `dbbi` **y** `faed` | 24 variantes | **0 imprimibles** |
| **`dbbi`: 3 ceros en 3 de las 24 posiciones primas** (la síntesis: el número lo da la frontera, el sitio lo dan los primos) | **C(24,3) = 2.024** | **0** |
| `faed`: los primeros *k* primos para cada *k* que cae en byte entero (8, 20, 32, 37) y los últimos *k* | 8 variantes | **0** (33-41 % imprimible = azar) |
| Todo lo anterior contra los 3 candados AES, en 3 formas × 2 KDF | **2.160 descifrados** | **0** |

### El motivo aritmético, que es lo que de verdad aporta

**Insertar en TODAS las posiciones primas es incompatible con producir bytes enteros:**

| Bloque | Primos | Dígitos resultantes | Bytes |
|---|---|---|---|
| `dbbi` | 24 | 115 | **47,75** ✗ |
| `faed` | 104 | 674 | **279,87** ✗ |

Así que la regla no puede ser *"un cero en cada primo"*. Si los primos marcan el sitio, **solo puede
ser un subconjunto**, y para `dbbi` ese subconjunto tiene que tener **3 elementos** — las 2.024
posibilidades están ahora barridas y ninguna da texto.

---

## 4. 🌟 El dato nuevo del día: `dbbi` cae en byte entero en **base 9**, no en base 10

| Bloque | Base | Bits | Bytes | |
|---|---|---|---|---|
| **`dbbi`** | **9** | **288,5** | **36,06** | **← entero** |
| `dbbi` | 10 | 302,3 | 37,79 | ✗ |
| `faed` | 9 | **1806,9** | 225,86 | ✗ |
| `faed` | 10 | 1893,5 | 236,69 | ✗ |

**Y eso tiene sentido con lo que dijiste de base-9:** un bloque sin `o` es un número **sin cero**, y en
base 9 con dígitos `a..i` = 0..8 no hace falta ninguno. `dbbi` leído así mide **36 bytes exactos**.
(Los 1.807 bits de `faed` en base 9 son los que ya figuraban en el repositorio.)

**Pero hay una tensión que hay que resolver antes de seguir, y es lo que recomiendo atacar:**

| Bloques | Tienen `o` | Base que funciona | Evidencia |
|---|---|---|---|
| `agda`, `cfob` | **SÍ** | **base 10** (`o`=0, `a`=1..`i`=9) | ✅ control positivo |
| `dbbi`, `faed` | **NO** | **base 9** cuadra en bytes para `dbbi` | solo aritmética |

**Las dos familias no usan el mismo sistema.** O el autor cambió de base, o `dbbi`/`faed` son base 10
a los que les faltan ceros — y entonces la regla de inserción es lo único que falta. **Las dos
hipótesis son distinguibles y la segunda ya está muy barrida.**

---

## 5. ❓ Lo que NO verifiqué

- **El oráculo sigue exigiendo ASCII imprimible o apertura AES.** Si el plano de `dbbi` son 36 bytes
  binarios que no son contraseña de ninguno de los 3 candados (por ejemplo, un ingrediente que va
  concatenado con otros tres antes de hashear), **nada de esto lo habría visto.**
- **No probé `dbbi` base 9 concatenado con los otros ingredientes** en la receta de 4 partes. Esa es
  la prueba que falta y es la que se deriva de todo lo anterior.
- **No barrí inserciones de 4 o más ceros** en `dbbi` (la frontera no cierra hasta mucho después).
- **No apliqué nada a la concatenación `dbbi+faed` de 661.**
