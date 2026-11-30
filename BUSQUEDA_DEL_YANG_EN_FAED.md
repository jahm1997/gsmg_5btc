# La búsqueda del `YANG` en `faed` — hipótesis probada, y no se sostiene

> ## ⚠️ ESTE INFORME SE HIZO CON UNA BÚSQUEDA ROTA — leer antes `REVISION_DEL_YANG_CON_TU_ARCHIVO.md`
>
> Cuando escribí *"`YANG` no aparece en ningún `.txt` del proyecto"*, usé `glob.glob('*.txt')`, que
> **no entra en subcarpetas**. El archivo de jahm1997 `formulas/textoCifradoCompleto.txt` nunca entró
> en la búsqueda. **Decir "no existe" con una búsqueda así es un fallo de método, aunque la
> conclusión sobre el `YANG` se sostenga.**
>
> **Lo que cambia tras revisar su archivo:**
> - `YANG` **tampoco está** en su texto descifrado (verificado en su propio archivo). La conclusión
>   aguanta.
> - **Pero `BIT` SÍ está, en la posición 135, y yo no lo busqué.** Está en las cuatro copias. **Ese
>   hallazgo es suyo.** El par del texto no es `YIN`+`YANG`: es **`YIN`+`BIT`**.
> - Las menciones a `YINGYANG`/`YINYANG` en su archivo (líneas 59 y 67) son salida de una búsqueda en
>   un diccionario de palabras inglesas que contienen `YIN`, no hallazgos en `faed`.


**Fecha:** 2026-11-10 · Tu hipótesis: *"si `YIN` sale en ese texto debe tener algo oculto, es como el
`RAB` y el `BIT` de `RABBIT`"*. **Era una hipótesis legítima con precedente en tu propio trabajo.
La probé a fondo. No se sostiene, y el motivo está medido.**

---

## 1. `YANG` no aparece en ninguna parte

| Archivo | `YIN` | `YANG` | `YAN` | `ANG` |
|---|---|---|---|---|
| `faed_100_percent_canonical_vic.txt` | **125** | — | — | — |
| `faed_texto_descifrado_final.txt` | **125** | — | — | — |
| `faed_texto_master_resuelto.txt` | **125** | — | — | — |
| `faed_vic_annealing_best.txt` | **125** | — | — | — |
| `faed_vic_descifrado_candidato.txt` | **125** | — | — | — |

**Ni `YANG`, ni siquiera sus fragmentos `YAN` o `ANG`.** Y barriendo **todos** los `.txt`
descifrados del proyecto: `YANG` no aparece en ninguno.

**Diferencia con tu caso del `RAB`:** ahí apareció `RAB` y la lectura fue *"falta encontrar el
`BIT`"*. Aquí aparece `YIN` y **la otra mitad no está en ninguna salida**.

### La posición del `YIN`

Está en el **125**, que **no es primo**. Es **5³**, un cubo perfecto. No encontré ninguna propiedad
que lo conecte con la estructura del puzzle (los primos, las posiciones del tablero, los 91/570).

---

## 2. ¿Podrían coexistir bajo alguna clave? Sí — y por eso no prueba nada

Lo planteé como un problema exacto y finito, no como una búsqueda a ciegas:

```
YIN  en la posición q  exige:  T[q]→Y, T[q+1]→I, T[q+2]→N
YANG en la posición p  exige:  T[p]→Y, T[p+1]→A, T[p+2]→N, T[p+3]→G

Para que UNA sola clave biyectiva produzca los dos:
   T[p] == T[q]      (los dos tokens son la Y)
   T[p+2] == T[q+2]  (los dos tokens son la N)
   y los 5 tokens implicados deben ser distintos entre sí
```

**Resultado: 353 pares de posiciones compatibles.**

**Ese número es la clave del asunto.** Que `YIN` y `YANG` quepan juntos **no es un hallazgo**: hay
353 formas distintas de colocarlos en ese flujo de 436 tokens. Encontrar una no significa nada por sí
solo.

---

## 3. La prueba que decide: ¿alguna de esas claves da inglés?

Si la hipótesis fuera cierta, **forzar `YIN` + `YANG` debería ayudar** a que el resto del texto se
lea en inglés. Si es casualidad, forzarlos **estorba**.

**Método:** trepado de colina sobre las 353 restricciones, puntuando con un modelo de bigramas
construido **con el texto del propio autor** (los planos de las fases 2, 3 y 3.2) — **sin inyectar ni
una palabra del puzzle**, que es el error que fabricó `POINT TO YIN`. Y el nulo: los mismos 353
arranques **sin ninguna restricción**.

| | Mejor puntuación | Media | sd |
|---|---|---|---|
| **CON** la restricción `YIN`+`YANG` | **−6,1353** | −6,2705 | — |
| **SIN** restricción (nulo, mismos arranques) | **−6,1083** | −6,1544 | 0,0286 |

| | |
|---|---|
| **z del mejor con restricción** frente al nulo | **0,67** |
| ¿El mejor **sin** restricción supera al mejor **con**? | **SÍ** |

**Forzar que aparezcan `YIN` y `YANG` no mejora el inglés: lo empeora.** El mejor resultado sin
restricción alguna puntúa más alto que el mejor con ella.

El texto que sale del mejor caso con restricción, para que lo veas:

```
IAEROEERINTRATSSONARNIERRDRGVMAEROXIAENFONRABESASTASLNEWGIYIMWATWAMEYANGTEADOEEOAITANDNRTEWIAAINUASKEEIFSNOAEK
```

Ahí está el `YANG` — y alrededor, ruido.

---

## 4. Veredicto

**La hipótesis era buena y estaba bien fundada en tu precedente del `RAB`/`BIT`. Pero no se sostiene:**

1. `YANG` **no aparece** en ninguna salida existente, ni sus fragmentos.
2. Que los dos quepan juntos **no es raro**: hay 353 formas.
3. **Forzarlos no mejora el inglés** — z = 0,67, y el nulo gana.

Esto es coherente con las tres vías que ya habían refutado la hipótesis VIC para `faed`: tu test nulo
(z = 0,20), el χ² contra las distribuciones del modelo (43,7 frente a 115–516), y los test nulos sobre
`dbbi` (z = 0,07 y z = −0,01).

**Cuatro métodos independientes, el mismo veredicto.**

---

## 5. Lo que esto NO refuta

**El `yinyang` como ingrediente sigue siendo del autor** — lo nombra en su mensaje maestro de 2023.
Lo que queda refutado es que **su valor esté escondido dentro de `faed` como una palabra legible**.

Y eso encaja con la otra frase de ese mismo mensaje:

> **`itsinfrontofyoureyesbutyourenotseeingit`**

**Si está delante de los ojos, no está cifrado dentro de `faed`.** Los dos ingredientes que SÍ están
demostrados (`matrixsumlist` y `lastwordsbeforearchichoice`) salen del **tablero** y de la **sopa
legible**, no de los bloques sin decodificar.

---

## 6. ❓ Lo que no verifiqué

- **Probé `YANG` en inglés.** No probé `YIN YANG` con separador, ni variantes como `YINYANG` de
  corrido, ni `YANGYIN`.
- El trepado usa **2.000 iteraciones por arranque**. Con más iteraciones las puntuaciones subirían,
  pero **las dos ramas igual**, así que la comparación se mantiene.
- **No he mirado `dbbi`** con esta misma prueba; solo `faed`.
