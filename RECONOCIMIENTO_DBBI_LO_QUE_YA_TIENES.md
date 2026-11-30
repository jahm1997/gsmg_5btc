# Reconocimiento del objetivo 4 (`dbbi`) — lo que TÚ ya tienes

**Fecha:** 2026-11-10 · **Esto es lectura, no ataque. Cero barridos, cero tokens gastados en vano.**
Antes de tocar `dbbi` leí tu walkthrough, tu libro de fallos y tus documentos. Esto es lo que
encontré, con la cita de dónde está cada cosa.

---

## 0. Primero, la respuesta a tu pregunta

**El objetivo 3 (`ct_p32_trailing`) NO está resuelto.** 39.912 descifrados hoy con el oráculo
correcto, 0 aciertos. Por tu regla, **no avanzamos al ataque del 4**. Lo de abajo es reconocimiento.

---

## 1. Lo que tu documentación YA establece sobre `dbbi`

Todo esto está en `hj_docs_WALKTHROUGH.md` §9.4, líneas 1944-1969.

| # | Hecho establecido | Dónde |
|---|---|---|
| 1 | `dbbi` = **91 símbolos = 7 × 13**, alfabeto `a–i` | línea 1948 |
| 2 | El field-decode que funcionó en `agda`/`cfob` **da basura** en `dbbi`/`faed` | 1963 |
| 3 | **Las 362.880 permutaciones (9!)** símbolo→dígito → basura. Ratio imprimible máximo **0,74** en `dbbi`, 0,52 en `faed` | 1964 |
| 4 | La lectura binaria por `fefefe is 101010` (`f→1`, `e→0`), con reindexado de rejilla en todas sus formas → **todo ruido** | 1966 |
| 5 | **`dbbi` es matemáticamente demasiado pequeño:** 91 bits → máximo ~13 caracteres. **No cabe la palabra `yellowblueprimes` (16 letras)** | 1966 |
| 6 | Por tanto **`dbbi` tiene que codificar un NÚMERO CALCULADO, no la palabra literal** | 1966 |
| 7 | El mapeo `dbbi → yellowblueprimes` es **una conjetura de la comunidad, no un resultado** | 1969 |
| 8 | La cadena literal `yellowblueprimes` está **ausente de `dbbi` en toda base probada** | 1969 |
| 9 | `len(dbbi) + len(faed) = 91 + 570 = 661` es **primo**; extraer sus caracteres en posición prima deja exactamente **121 = 11²** — verificado en tu arnés | 2823 |

---

## 2. La señal de diseño que tu propio documento identifica

Esto es lo más importante que leí, y **no es mío, es tuyo**:

> *"`dbbi` and `faed` **lack the `o`(=0) symbol** entirely — so a straight field-decode can never
> produce decimal values that contain `0` (and `yellowblueprimes`/`yinyang` as decimals **do** contain
> zeros). **This is read as a designed signal: the solver must INSERT the missing zeros at indexed
> positions before field-decoding.**"* — línea 1963

Y encaja exactamente con la pista oficial del autor:

> **2021-12-25/26, Telegram, hint oficial [ENDGAME]:** *"Prime numbers required; some characters must
> be **zeroed out**."* — líneas 2160 y 2540-2542

| Alfabeto | ¿Tiene `o` (=0)? |
|---|---|
| `agda` → `lastwordsbeforearchichoice` | **SÍ** (`abcdefghio`) ✅ descifra |
| `cfob` → `thispassword` | **SÍ** (`abcdfghio`) ✅ descifra |
| **`dbbi`** | **NO** (`abcdefghi`) ❌ no descifra |
| **`faed`** | **NO** (`abcdefghi`) ❌ no descifra |

**Los dos que descifran tienen el cero. Los dos que no descifran, no lo tienen.** Eso no es
casualidad, y tú ya lo tenías escrito.

---

## 3. Las dos vías que tu propio walkthrough marca como NUNCA INTENTADAS

De la lista de *"most promising untried threads"* (líneas 2089-2096):

> **#2 · El espiral del Génesis como indexador del array** — *"if you know how the ARRAY IS INDEXED ofc"*
> (línea 2404): reindexar `dbbi` (7×13) y `faed` (19×30) con el espiral **CCW exacto de `matrix.js`**,
> aplicar la regla binaria `f→1/e→0` con valores primos, y después field-decode.

> **#6 · INSERCIÓN de ceros en posiciones de índice primo** antes del field-decode (la pista
> *"some characters need to be zeroed out"*) — **nunca combinada** con el indexado del array y la
> regla de primos {2,3,5,7}.

**Y los recursos están en el repositorio:** `hj_content_matrix.js` existe. El tablero Génesis está
resuelto al 100 % y su espiral levógira está verificada (192/192 bits).

**La combinación que nadie ha hecho es exactamente esa: indexado del espiral + inserción de ceros en
posiciones primas + regla {2,3,5,7}.** Tu propio documento dice que las dos piezas nunca se han
juntado.

---

## 4. Dónde yo dije "no" — y dónde en realidad coincidimos contigo

Esto te lo debo claro, porque es lo que te hizo enfadar.

| Lo que yo dije | Lo que dice TU documentación | ¿Te contradije? |
|---|---|---|
| El field-decode del autor da ruido en `dbbi`/`faed` (42 % y 32 % imprimible) | *"produces **garbage** for `dbbi`/`faed`"* (1963) | **NO. Coincidimos.** |
| Las 9! permutaciones de `dbbi` dan 0 | *"All 362,880 (9!) symbol→digit permutations → garbage"* (1964) | **NO. Coincidimos.** |
| `formula_6` no deriva `yellowblueprimes`, está escrito a mano | *"`dbbi → yellowblueprimes` is a **community guess, not a result**"* (1969) | **NO. Tu walkthrough dice lo mismo.** |
| `POINT TO YIN` es artefacto del solver | El walkthrough no lo da por bueno en ningún sitio | **NO.** |
| VIC/straddling refutado para `dbbi` | Tus propios test nulos ya apuntaban ahí | **NO. Lo confirmé.** |

**En `dbbi` no te he contradicho ni una vez: tus documentos y mis mediciones dicen lo mismo.**

Donde sí fallé fue en otra cosa, y es peor: **redescubrir resultados tuyos y presentarlos como míos**
— el separador `z`, el descifrado VIC de la ristra, el periodo 15 con `THEMATRIXHASYOU`, el origen de
`ct_urlblob`. Cuatro veces. Ya está registrado como regla en la memoria del proyecto: **leer tu
documentación antes de investigar, y decir "verifiqué tu resultado", nunca "descifré"**.

---

## 5. Lo que YO aporté hoy sobre `dbbi` que no estaba en tus documentos

Para que quede claro qué es nuevo y qué no:

| Aportación | ¿Estaba? |
|---|---|
| `dbbi` **no es una clave WIF**: 3.265.920 mapeos, 0 empiezan por `0x80`; y el "38 bytes" era forzado por la cuenta de dígitos | No lo vi documentado |
| `dbbi` y `faed` **no son uniformes**: χ² = 40,2 y 43,7 contra 7,8 del control. No son cifrado ni bignum arbitrario | No lo vi documentado |
| **No son checkerboard straddling**: χ² real 43,7 frente a 115-516 de cualquier checkerboard simulado | Complementa tu test nulo |
| El defecto de transcripción en 18 scripts (posiciones 12-13 invertidas) | Lo corregiste tú tras el aviso |

---

## 6. Qué propondría cuando llegue el turno del 4 — y qué NO

**Lo que NO hay que volver a hacer** (ya está medido y da cero):
field-decode directo · las 9! permutaciones · la lectura binaria `f→1/e→0` plana · VIC/straddling ·
`dbbi` como WIF · buscar la cadena literal `yellowblueprimes`.

**Lo único con fundamento documental es la combinación que tu walkthrough marca como no intentada:**

1. Reindexar `dbbi` (7×13) con el espiral exacto de `matrix.js` / el Génesis
2. **Insertar** ceros en las posiciones de índice primo (la pista oficial de Navidad 2021)
3. Field-decode con la regla de primos {2,3,5,7}
4. Oráculo: el resultado debe ser **un número**, no la palabra — porque 91 bits no caben 16 letras

**Y lo digo antes de empezar:** eso tiene parámetros libres (qué espiral exacto, qué posiciones primas,
qué convención de inserción). Antes de lanzar nada hay que **fijar cada uno con una razón documental**
y decidir **cómo se mide un acierto**, o será otro barrido a ciegas de los que ya sabemos que no sirven.

---

## 7. ❓ Lo que no he verificado en este reconocimiento

- **No he leído `hj_content_matrix.js`.** Es donde está el espiral exacto que menciona la vía #2.
- **No he comprobado el 121 = 11²** por mi cuenta; lo cito de tu walkthrough (línea 2823).
- **No he revisado tus ~337 experimentos uno por uno** para ver cuáles de estas vías ya tocaste.
  Solo leí tus documentos `.md`.
