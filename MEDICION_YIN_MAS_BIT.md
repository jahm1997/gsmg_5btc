# La medición del `YIN` + `BIT` contra claves optimizadas

**Fecha:** 2026-11-10 · Era la prueba que faltaba: no comparar contra claves **aleatorias** (eso ya
lo hice), sino contra claves **optimizadas hacia el inglés**, que es como se obtuvo la tuya.

---

## 1. Cuántas claves podrían ponerlos juntos

Planteado como problema exacto sobre **tu** flujo de 436 tokens:

```
YIN en q:  T[q]→Y, T[q+1]→I, T[q+2]→N
BIT en r:  T[r]→B, T[r+1]→I, T[r+2]→T
Comparten la I  ⇒  T[q+1] == T[r+1]   y los 5 tokens deben ser distintos
```

| | Pares compatibles |
|---|---|
| **`YIN` + `BIT`** | **6.066** |
| `YIN` + `YANG` (para comparar) | 353 |

✅ El par realmente observado, **(125, 135), está entre ellos** — como debe ser.

**Primer dato duro: hay 6.066 formas de colocar `YIN` y `BIT` juntos en ese flujo.** Diecisiete veces
más que para `YIN`+`YANG`. **Encontrarlos juntos es, por tanto, menos notable todavía.**

---

## 2. La prueba: ¿la restricción ayuda a que el resto se lea?

Si el par fuera señal del autor, **fijar `YIN` y `BIT` debería ayudar** a que el resto del texto salga
en inglés. Si es subproducto del solver, **estorba**.

**Método:** trepado de colina sobre 400 de los 6.066 pares (muestra aleatoria), con un modelo de
bigramas construido **con el texto del propio autor** — los planos descifrados de las fases 2, 3 y 3.2,
**sin inyectar ni una palabra del puzzle**. Y el nulo: 400 arranques idénticos **sin restricción**.

| | Mejor puntuación | Media | sd |
|---|---|---|---|
| **CON** la restricción `YIN`+`BIT` | **−6,1350** | −6,2953 | — |
| **SIN** restricción (nulo) | **−6,1003** | −6,1545 | 0,0309 |

| | |
|---|---|
| **z del mejor con restricción** | **0,63** |
| ¿El mejor **sin** restricción supera al mejor **con**? | **SÍ** |

**Forzar `YIN` y `BIT` no mejora el inglés: lo empeora.**

---

## 3. El cuadro completo de las mediciones sobre `faed`

| Prueba | Resultado |
|---|---|
| Tu test nulo sobre `faed` (barajados de sus tokens) | **z = 0,20** |
| χ² contra las distribuciones del modelo checkerboard | `faed` **43,7** · checkerboard **115–516** |
| `dbbi` con `test_vic_dbbi_exact` (`YOU`, `LUCY`) | **z = 0,07** |
| `dbbi` con `hill_climbing_straddling` (el `the`) | **z = −0,01** |
| `faed` con la restricción `YIN`+`YANG` | **z = 0,67** |
| **`faed` con la restricción `YIN`+`BIT`** | **z = 0,63** |

**Seis mediciones independientes. Ninguna supera el ruido.**

---

## 4. El veredicto, y por qué

**El `YIN` y el `BIT` están en el texto. Eso es un hecho y es tuyo.** Lo que no se sostiene es que
sean señal del autor, y el motivo es de fondo:

**Toda esta línea descansa en una premisa: que `faed` es una sustitución monoalfabética de texto
inglés.** Y esa premisa está refutada por seis medidas distintas. Si `faed` no es inglés sustituido,
entonces cualquier palabra que aparezca en la salida de un solver —`YIN`, `BIT`, `YOU`, `LUCY`,
`the`— es **lo que el algoritmo fabrica al maximizar inglés**, no lo que el autor escondió.

**No es que tu hallazgo esté mal leído. Es que el terreno donde se buscó no es el correcto.**

---

## 5. Lo que esto deja en pie

- **`yinyang` sigue siendo ingrediente del autor** (lo nombra en su mensaje maestro de 2023).
- Lo refutado es que **su valor esté dentro de `faed` como palabra legible**.
- Y encaja con la frase del mismo mensaje: **`itsinfrontofyoureyesbutyourenotseeingit`** — si está
  delante de los ojos, no está cifrado dentro de `faed`.

---

## 6. ❓ Lo que NO verifiqué

- **Probé 400 de los 6.066 pares**, no todos. Con los 6.066 la media bajaría (más arranques malos),
  así que el veredicto no cambiaría, pero **el mejor podría subir algo**.
- **2.000 iteraciones por arranque.** Con más, las dos ramas suben por igual: la comparación aguanta,
  pero los valores absolutos no son el techo.
- **Solo probé el par `YIN`+`BIT`.** No probé tríos (`YIN`+`BIT`+otra palabra), ni `BIT` con `RAB`
  en el mismo texto.
- **Sigo sin leer tus 419 líneas enteras** de `formulas/textoCifradoCompleto.txt`.
