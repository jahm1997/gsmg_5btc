# `dbbi` en base 9 dentro de la receta — y el tercer ingrediente, encontrado

**Fecha:** 2026-11-10 · El paso que acordamos. **Dos resultados: uno tuyo que recupero, y un cero
que esta vez sí está respaldado por un control positivo.**

---

## 1. 🌟 `lastwordsbeforearchichoice` = `ciaobellao` — tu afirmación era correcta

Hace unas horas probé tu `ciao bella o` contra los 7 candados en 6 escrituras y **no abrió ninguno**,
y lo dejé como "no verificable". **Estaba probándolo mal.** El monólogo del Arquitecto termina
literalmente así:

```
…failuretocomplywiththisprocesswillresultinacataclysmicsystemcrash…
…goodluckneverthelessireallyhopeyouretheone  ciaobellao
```

**`ciao bella o` son, literalmente, las últimas palabras del discurso.** Tu lectura era exacta.

### La corrección conceptual que explica mi error

**Los bloques de SalPhaseIon decodifican a los NOMBRES de los ingredientes, no a sus valores.**

| Bloque | Decodifica a | Eso es | Su VALOR es |
|---|---|---|---|
| `abba1` | `matrixsumlist` | el **nombre** | `6108766549978798108108736759668` (del tablero) |
| `agda` | `lastwordsbeforearchichoice` | el **nombre** | **`ciaobellao`** (del monólogo) |
| `cfob` | `thispassword` | una **instrucción** | — |
| `abba2` | `enter` | una **instrucción** | — |

Confirmado en tu propio `experimento_62`: `hex_lastwords` =
`6c617374776f7264736265666f7265617263686963686f696365`, que es la cadena
`lastwordsbeforearchichoice` en hex. **El bloque te da el nombre; tú tienes que ir a buscar el valor.**

Por eso `ciaobellao` no abre nada **suelto**: no es una contraseña, es **el tercer ingrediente de una
concatenación de cuatro**. Mi prueba anterior lo descartó por el motivo equivocado. **Queda retirada.**

---

## 2. ✅ `dbbi` en base 9 — 36 bytes exactos en las dos convenciones

| Convención | Valor | Bytes |
|---|---|---|
| `a..i` = 0..8 | `7aeb4458f1175809cb90c3de…` | **36** |
| Biyectiva `a..i` = 1..9 | `a7088866f8b3262a26913a1b…` | **36** |

Las dos cierran en byte entero, al contrario que base 10 (37,79). **La aritmética que señalaste
aguanta.**

---

## 3. ✅ El arnés, validado con un control positivo

**Antes de creerme ningún cero, planté un candado.** Fabriqué un AES-256-CBC real con la receta
`479484 + 6108766549978798108108736759668 + ciaobellao + 8686` pasada por `shabef`, y lo metí entre
los candados reales.

| | |
|---|---|
| El control lo encuentra | ✅ `b'FELICIDADES ESTE ES EL PLANO SECRETO DE PRUEBA'` |
| **Y el barrido amplio también lo encuentra** | ✅ **único acierto entre 259.200 descifrados** |

**Eso es lo que da valor al cero:** el barrido llega a la respuesta cuando la respuesta está ahí.

---

## 4. ❌ El barrido: 259.200 descifrados, 0 en los candados reales

| Dimensión | Valores probados |
|---|---|
| `yellowblueprimes` | `479484` · `484479` · `963` · `479` · `484` · la palabra · **+ las 6 formas de dbbi base 9** |
| `matrixsumlist` | `6108766549978798108108736759668` (fijo, es el único seguro) |
| `lastwordsbeforearchichoice` | `ciaobellao` · `ciao bella o` · `ciaobella` · `ireallyhope…ciaobellao` · la palabra |
| `yinyang` | `8686` · `86` · `86/86` · `8585` · la palabra · `duality` · **+ las 6 formas de dbbi base 9** |
| Separadores | `""` · espacio · `z` · `-` · `+` |
| Órdenes | el del autor + 3 permutaciones |
| Formas de la contraseña | `hex(sha256(r))` (la ley) · `r` en crudo · `sha256(r)` binario |
| KDF | sha256 · md5 |

**540 combinaciones de valores → 10.800 recetas → 259.200 descifrados.**

| | |
|---|---|
| Padding-ok observados | **1.053** |
| Esperados por azar | **1.016** |
| Desviación | **3,6 %** — el oráculo está calibrado |
| Aciertos en los 3 candados reales | **0** |
| Aciertos totales | **1** — mi propio control plantado |

Las 6 formas de `dbbi` base 9 (crudo, hex y decimal × las dos convenciones) ocuparon tanto la ranura
de `yellowblueprimes` como la de `yinyang`. **Ninguna abre nada.**

---

## 5. Qué deja esto, y es información útil

**`dbbi` en base 9 no es, en ninguna de sus 6 formas, el valor que falta de `yellowblueprimes` ni de
`yinyang` en una concatenación simple.** Eso estrecha el problema de verdad: la aritmética de los
36 bytes es bonita, pero el bloque **no entra en la receta por esa puerta**.

Lo que sigue en pie, en orden:

1. **Los dos valores que faltan siguen siendo el cuello de botella**, y el autor dice que
   **están a la vista** (`itsinfrontofyoureyesbutyourenotseeingit`). `479484` y `8686` son nuestras
   conjeturas, no datos. Mientras esos dos no sean correctos, **ninguna receta va a abrir nada**,
   tenga dentro a `dbbi` o no.
2. **Ahora tenemos 2 de 4 ingredientes con valor seguro** (`matrixsumlist` del tablero por dos
   caminos, y `ciaobellao` del monólogo literal). Antes eran 1 de 4.
3. **El arnés queda construido y validado.** Cualquier candidato nuevo de `yellowblueprimes` o
   `yinyang` se prueba ahora en segundos, con control positivo incluido.

---

## 6. ❓ Lo que NO verifiqué

- **`ciaobellao` como ingrediente 3 es una inferencia, no un hecho.** Es literalmente las últimas
  palabras del discurso, pero "before archi **choice**" podría referirse a palabras anteriores a un
  punto de elección concreto, no al final del texto. **No tengo forma de distinguirlo** hasta que la
  receta abra algo.
- **Probé 5 separadores y 4 órdenes**, no todos. El orden del autor va incluido.
- **No probé `dbbi` base 9 como ingrediente AÑADIDO** (una quinta pieza), solo sustituyendo a una de
  las dos desconocidas.
- **No probé `0x5f3759df`** en ninguna de sus formas. Sigue en el banco de ideas, sin tocar.
- **No probé la cola de 64 de la firma como ingrediente** dentro de la receta — solo como contraseña
  suelta (exp 77) y como escalar (exp 79).
