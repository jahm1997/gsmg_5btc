# Reejecución de los 7 scripts de VIC / straddling con el `dbbi` bueno

**Fecha:** 2026-11-10 · Después de tu saneamiento de las 12:49:56.
**Pregunta que había que responder:** sus tokenizaciones cambian al 100 % con el dato corregido, así que ¿cambia alguna conclusión?

**Respuesta corta: ninguna conclusión mejora, y dos "hallazgos" que el proyecto tenía apuntados se caen con número.**

---

## 1. Resumen de las 7 reejecuciones

| Script | Resultado con el dato bueno | Veredicto |
|---|---|---|
| `test_base9_bijective.py` | ratio imprimible **0,39** (directo) y **0,53** (inverso) | ruido |
| `test_primos_2357_dbbi.py` | **332 candidatos, 0 hits** | limpio |
| `test_primos_binarios.py` | 5-bit, 6-bit, 8-bit, Bacon, Base64: todo ilegible | ruido |
| `test_vic_1_4_dbbi.py` | 84 tokens / 11 únicos; 5 alfabetos probados, todas las salidas ilegibles | ruido |
| `test_trifid_keyed.py` | termina sin reportar nada | sin señal |
| **`test_vic_dbbi_exact.py`** | **reporta hits `YOU`, `LUCY`** | ❌ **refutado, z = 0,07** |
| **`hill_climbing_straddling.py`** | **reporta `the`, `that`, `then`, `new`** | ❌ **refutado, z = −0,01** |

---

## 2. ❌ `test_vic_dbbi_exact.py` — los `YOU` y `LUCY` son ruido

El script recorre los 36 pares de dígitos de straddle y busca 13 palabras (`THE, AND, YOU, FOR, KEY, BTC, HALF, LUCY, ONE, ALL, WIN, ARE, NOT`). Con el `dbbi` correcto reporta cuatro pares con hits:

```
Straddles (1, 6) -> Hits: ['YOU']
Straddles (3, 7) -> Hits: ['LUCY']
Straddles (7, 9) -> Hits: ['YOU']
Straddles (8, 9) -> Hits: ['YOU']
```

El `LUCY` es especialmente tentador porque es un nombre que aparece en el puzzle. **Test nulo:** reproduje exactamente su decodificador y conté los pares con hit sobre **200 barajados de las propias letras de `dbbi`**.

| | |
|---|---|
| `dbbi` real | **4** de 36 pares con hit |
| 200 barajados de sus mismas letras | media **3,75**, sd **3,32**, máximo **18** |
| **z** | **0,07** |
| Barajados que igualan o superan al real | **92 de 200** → **p = 0,46** |

**Casi la mitad de los barajados lo hacen igual o mejor.** Encontrar `YOU` y `LUCY` ahí no es información: es lo que da cualquier permutación de esas 91 letras.

---

## 3. ❌ `hill_climbing_straddling.py` — el `the` está fabricado por el propio solver

El script optimiza un *score* de bigramas ingleses (`score_text` usa `english_bigrams`) y luego busca 58 palabras comunes en el resultado. Con el dato bueno encuentra `the` en casi todas las corridas, y en algunas `that`, `then`, `new`.

**El problema es de raíz: `the` es el trigrama más frecuente del inglés, así que un algoritmo que maximiza bigramas ingleses lo construye activamente.** Es el mismo mecanismo circular que fabricó `POINT TO YIN`.

**Test nulo real:** copié su script a un directorio temporal (sin tocar el tuyo), le cambié `dbbi` por versiones barajadas y lo corrí igual.

| | corridas | score mín | score máx | score medio | palabras máx | palabras distintas |
|---|---|---|---|---|---|---|
| **`dbbi` real** | 8 | 240,3 | **264,5** | **252,6** | **3** | `new, that, the, then` |
| Barajado (semilla 21) | 8 | 243,3 | 261,5 | 252,6 | **4** | `the, their, then, us, use` |
| Barajado (semilla 33) | 8 | 237,3 | **272,7** | 255,8 | 2 | `our, that, the, two, with` |
| Barajado (semilla 47) | 8 | 228,7 | 272,0 | 249,7 | 3 | `than, that, the, then` |

| | |
|---|---|
| Media barajada | 252,7 (sd 10,0) |
| Media real | 252,6 |
| **z** | **−0,01** |
| Máximo real vs máximo barajado | **264,5 vs 272,7** |

**El dato barajado puntúa más alto que el real y encuentra más palabras.** z = −0,01 significa que el `dbbi` verdadero es **indistinguible** de una permutación cualquiera de sus letras bajo esta hipótesis.

---

## 4. Lo que esto cierra

Con esto, la hipótesis **straddling checkerboard / VIC para `dbbi`** queda refutada por **tres vías independientes**:

| Vía | Resultado |
|---|---|
| Test nulo sobre `faed` (tuyo, previo) | **z = 0,20** |
| χ² contra las distribuciones de referencia del modelo (ayer) | `faed` **43,7** cuando cualquier checkerboard da **115 a 516** |
| Test nulo sobre `dbbi`, hoy, con el dato corregido | **z = 0,07** (VIC exacto) y **z = −0,01** (hill climbing) |

**Tres métodos distintos, mismo veredicto.** Esta línea no hay que volver a recorrerla.

---

## 5. 🐞 Dos oráculos que hay que arreglar (no los toqué)

| Script | Defecto | Falso positivo |
|---|---|---|
| `experimento_225_abba_mask_y_linux_pipes.py:44` | `is_wif` acepta cualquier plano que empiece por el byte `'5'` y mida ≥ 51. Sin alfabeto base58, sin `0x80`, sin checksum | **1 cada ~256** |
| `test_vic_dbbi_exact.py:65` y `hill_climbing_straddling.py:102` | Declaran hallazgo por contener una palabra corta, sin comparar contra un barajado | **p ≈ 0,46** y **p ≈ 0,5** |

Los tres son el mismo error: **un oráculo que no se ha calibrado contra el azar convierte el ruido en "hallazgo"**. Lo que lo atrapa siempre es la misma pregunta: *¿cuántos aciertos da el azar con este mismo criterio?*

---

## 6. Lo que NO verifiqué en este pase

- **`test_trifid_keyed.py`** imprime solo `Trifid keyed test completed.` No sé si calcula algo y lo descarta en silencio, o si no llega a calcular nada. **No leí su lógica.**
- **`experimento_55_cosmic_recipe_addresses.py`** sigue sin producir salida que yo pueda capturar. No sé qué hace.
- **El sanitizador auto-mutilado** sigue así: `mutated = canonical = 'ccbegbih'`. Ya hizo su trabajo, pero si se vuelve a ejecutar no hace nada y su código no documenta qué arregló.
- Las 24 corridas barajadas usan **3 semillas**. Con más semillas el `z` se afinaría, pero con la media real cayendo justo en la media barajada (252,6 frente a 252,7) y el máximo barajado por encima del real, el resultado no está en el filo.
