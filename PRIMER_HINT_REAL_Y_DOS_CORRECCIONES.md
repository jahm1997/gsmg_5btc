# El "primer hint" real, y dos correcciones (una mía)

**Fecha:** 2026-11-10 · Continuación de `FUENTE_VIVA_GSMG_Y_SEPARADOR_Z.md`.

---

## 1. archive.org está caído

`web.archive.org` responde con una página propia: *"Internet Archive services are temporarily offline"*. No es un bloqueo nuestro ni un error de consulta — el CDX entero está fuera. La vía queda **pendiente, no cerrada**: se reintenta cuando vuelvan.

Mientras tanto fui al log del propio autor, que es mejor fuente que un snapshot.

---

## 2. Cuál es el "primer hint" de verdad

`hj_docs_CREATOR-LOG.md`, mensaje **#225 del 2019-04-22** — el primer HINT del log entero:

```
5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75
```

y acto seguido, **#226**: *"just try hit your options against that hash."*
Y **#257**: *"A hash which we provided as the website was giving a lot of token errors. With this hash the puzzlers can try their passwords instead of firing them at the website."*

Verificado aquí:
`sha256("theflowerblossomsthroughwhatseemstobeaconcretesurface")` = `5ac4078…6f75` ✅ (es la contraseña de la Fase 1).

**Esto reescribe la frase del envoltorio.** "Our first hint is your last command" no nombra un ingrediente: **declara el método.** Lo primero que el autor nos dio fue *un sha256 con la orden de hashear tus opciones y comparar*. Eso es, literalmente, el último comando. La frase es el autor documentando la **ley `shabef`** que ya tenemos demostrada — no una pista hacia una contraseña nueva.

### Lo que probé

666 candidatos (el digest, su preimagen, las órdenes #226 literales, y cada uno encadenado con `enter`, `thispassword`, `matrixsumlist`, su valor, `anstoo`, con y sin separador, con `z` y con `\n`) × 4 formas (cruda, `hex(sha256)`, digest crudo, doble-hash) × 4 candados × 2 KDF:

| | |
|---|---|
| Descifrados | **21.320** |
| Padding-ok | 86 (= azar, 21320/256 ≈ 83) |
| Legibles | **0** |

Y hay que decirlo: **el Exp 132 ya había probado el hash #225 y el poema** (229 candidatos, 0 hits). Mi barrido lo amplió con combinaciones y separadores; el núcleo ya estaba cubierto. **Terreno agotado, no terreno nuevo.**

---

## 3. Corrección mía: el separador `z` NO es un hallazgo nuevo

Ayer te lo presenté como algo que "nunca se probó". **Está escrito en `gsmg_repo/README.md`**, en el walkthrough público:

> *"We notice that `z` seems to be a separator for various segments…"*

Ese README también escribe el base64 partido 64|64 con `abba2` en medio, igual que yo lo "encontré". Y más importante: **tu propio proyecto ya lo tenía** — el Exp 19 identificó la `z` de la posición 64 que corta `salph_inner` e inserta `enter`, y el Exp 134 reconstruye la sopa con `z` como separador. Mi verificación byte a byte contra la fuente viva sigue siendo válida y el frente C sigue cerrado — pero **la estructura ya era conocida, por ti y por el walkthrough público.**

---

## 4. Corrección a mi propia recomendación: el poema DA la regla de composición

El otro hint del autor (2020-01-14), completo:

```
Roses are White but often Red.
Yellow has a number and so does Blue.
Go back to the first puzzle piece without further ado.
It might have shown you only one door, beware that the
rabbits nest may contain a whole lot more.
Hush hush.
```

Línea 2, literal: **"Yellow has a number and so does Blue."** — *a number*, singular, uno por color. Eso **excluye** la concatenación de las dos listas de primos que te propuse ayer. La regla es: **un número por color.**

Con la partición derivada de píxeles (recalculada aquí desde la paridad ASCII de la URL, 24/24):

| | Primos | Su número |
|---|---|---|
| Yellow (9) | 11, 23, 29, 47, 61, 67, 73, 79, 89 | **479** |
| Blue (15) | 2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83 | **484** |

En el orden del verso (Yellow primero) → **`479484`**.

*Por qué esto no se había visto:* el **Exp 216** sí atacó esa línea del poema, pero con la partición de `formula_6` (`{5,19}` → sumas 24 y 76 → probó `2476`, `yellow24blue76`). Partición equivocada, valor equivocado. **Yo mismo te recomendé ayer el valor equivocado por el otro lado** (la concatenación de los 44 dígitos). El verso del autor desempata: `479484`.

`479484` ya entró en el barrido de ayer (1.152 descifrados, 0 hits).

**Límite de esta lectura (añadido tras triple validación):** el verso fija *"un número por color"*, pero **no fija cuál**. En el propio proyecto hay al menos tres lecturas que cumplen "un número por color", y las tres tienen respaldo:

| Lectura | Yellow | Blue | Fuente |
|---|---|---|---|
| Suma de primos por celda (partición de píxeles) | 479 | 484 | este informe |
| Índices `{5,19}` de `formula_6` | 24 | 76 | Exp 216 — partición refutada, pero la lectura "un número" es la misma |
| El número dentro del propio color | `#FFF200` → 200 | — | `HALLAZGO_VISUAL_HUMANO.md` |

Así que `479484` es la candidata **mejor fundada en los píxeles**, no la única lectura del verso. Sin oráculo, sigue sin poder falsarse.

---

## 5. Dónde queda esto

| Frente | Estado |
|---|---|
| Transcripción de la sopa | **Cerrado.** Idéntica a la fuente viva |
| Estructura del envoltorio (`z`, 64\|64, `enter` en el corte) | **Conocida y confirmada.** No aporta contraseña |
| "Our first hint is your last command" | **Resuelto como método, no como ingrediente.** Es la ley `shabef` autodocumentada |
| `yellowblueprimes` | **Partición derivada (479/484) + regla fijada por el verso → `479484`** |
| `yinyang` | **Abierto.** Vive dentro de `salph_inner` |
| `salph_inner` | **Cerrado.** Único cuello de botella |
| archive.org | **Pendiente** (servicio caído) |

**El bloqueo real no es la falta de ideas: es la falta de oráculo.** `ct_cosmic` necesita `yellowblueprimes` **y** `yinyang` a la vez, y `yinyang` está dentro de `salph_inner`. Con los dos huecos abiertos, ninguna regla de composición es falsable. Cualquier avance tiene que venir de abrir `salph_inner` por un camino que **no** pase por el envoltorio, porque el envoltorio ya dijo todo lo que tenía que decir.
