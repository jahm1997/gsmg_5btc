# `dbbi`: el método confirmado, y la ley de la frontera de bytes

**Fecha:** 2026-11-10 · Nace de tu observación: *"tenemos el número 1... ojo"* y *"algunos valores es
necesario pasarlos a 0 para que el resultado pueda pasar por shabef"*. **Las dos son correctas y la
segunda tiene una consecuencia aritmética que no habíamos calculado.**

---

## 1. ✅ Control positivo: el método de decodificación queda confirmado

`a..i` = **1..9**, `o` = **0** → leer como decimal → entero → hex → bytes → ASCII.

| Bloque | Entrada | Salida |
|---|---|---|
| **`cfobfdhgdobdgooiigdocdaoofidh`** | 29 dígitos | **`thispassword`** ✅ |

**Y de paso resuelve una ambigüedad:** en el repositorio hay **tres** variantes de `cfob` (27, 29 y 29
caracteres). Solo **una** descifra. La canónica es `cfobfdhgdobdgooiigdocdaoofidh`; las otras dos
(`cfobfdhgdobdgooigdocdaofidh` y `cfobfdhgdobdgooiigdocadoofidh`) no producen nada.

---

## 2. 🌟 La ley de la frontera de bytes — por qué "zeroed out" no puede ser reemplazar

Tu razonamiento era: hay que poner ceros para que el resultado **pase por shabef**. Al medirlo salió
la restricción que lo gobierna.

| Bloque | Dígitos | Bits (`n·log₂10`) | Bytes | Texto real |
|---|---|---|---|---|
| `cfob` | 29 | 96,3 | **12,04** ✓ | `thispassword` (12) |
| `agda` | 63 | 209,3 | **26,16** ✓ | `lastwordsbeforearchichoice` (26) |
| **`dbbi`** | **91** | **302,3** | **37,79** ✗ | **no cierra en byte entero** |

**Reemplazar un dígito por 0 no cambia la longitud.** Así que mientras `dbbi` tenga 91 dígitos, el
número **nunca** va a caer en una frontera de bytes. **"Zeroed out" tiene que ser insertar ceros, no
sustituir.** Y al barrer cuántos hacen falta:

| Ceros insertados | Dígitos | Bytes | |
|---|---|---|---|
| +0 | 91 | 37,79 | |
| +1 | 92 | 38,20 | |
| +2 | 93 | 38,62 | |
| **+3** | **94** | **39,03** | **← la única frontera entera de 0 a 12** |
| +4 … +12 | 95-103 | 39,45 … 42,77 | ninguna |

**Y `dbbi` tiene exactamente TRES unos**, en las posiciones 1-based **[17, 45, 89]** — que es tu
hallazgo 2, y los tres son los únicos `a` del bloque. **Dos cantidades independientes coinciden en 3:**
la única inserción que cierra en bytes, y la cantidad de unidades que el autor dejó marcadas.

**Y tu lectura del `1` encaja aquí:** el 1 **no es primo ni compuesto**, es la unidad. Es el único
dígito que puede marcar *dónde va un cero* sin pertenecer a ninguna de las dos clases que el autor
nombra en sus pistas. Por eso son 3 y están aislados.

---

## 3. ❌ Lo que probé y cerró

| Prueba | Volumen | Aciertos |
|---|---|---|
| **Reemplazar** por 0: 10 reglas (posiciones primas, no primas, dígito primo `2357`, dígito compuesto `4689`, dígito 1, impares, pares, múltiplos de 7 y de 13) | 10 | **0** |
| **Reemplazar** por 0 exhaustivo, hasta 3 posiciones cualesquiera | **125.671** | **0** |
| **Insertar** 0 en cualquier posición, hasta 3 ceros | **125.671** | **0** |
| Los 3 unos como marcadores: `1→0`, `1→10`, `1→01`, `1→100`, `1→001`, `1→010`, borrar, y las 8 máscaras de insertar-tras-el-1 | 15 | **0** |

**El oráculo es excelente y por eso el cero vale:** 37-39 bytes todos imprimibles al azar tiene
probabilidad ≈ **(95/256)³⁷ ≈ 10⁻¹⁶**. Con 250.000 intentos el azar esperaba **0,000000000025**
aciertos. **Cualquier acierto habría sido real.** No hubo ninguno.

---

## 4. Lo que esto deja en pie, y lo que descarta

**Descartado:** que `dbbi` decodifique a **texto ASCII** por inserción o reemplazo de hasta 3 ceros.
Eso está cerrado con número, no por cansancio.

**En pie, y es lo que hay que atacar:** la ley de la frontera sigue valiendo. Si +3 es la única
inserción que cierra en 39 bytes y hay 3 unos, la coincidencia pide explicación. Las salidas posibles
que **no** probé:

1. **Que el resultado no sea ASCII sino hex** (39 bytes → 78 caracteres hex) — un plano de 39 bytes no
   tiene por qué ser legible; podría ser la entrada binaria de shabef directamente.
2. **Que los ceros vayan en posiciones primas y además se inserten** (probé insertar en cualquier
   posición, pero no filtré el oráculo a "primo": si el resultado es binario, el oráculo imprimible lo
   descarta por construcción).
3. **Que el orden sea otro**: insertar los ceros y *luego* aplicar la permutación del espiral o el
   indexado del tablero, que es justo lo que tu walkthrough dice que nunca se combinó.
4. **Que `faed` mande**: 570 dígitos → 1.893,5 bits → 236,7 bytes. Faltan ceros ahí también, y la
   cantidad que cierra en byte entero es calculable con la misma ley.

---

## 5. ❓ Lo que NO verifiqué

- **Solo probé hasta 3 ceros.** Con 4 o más la frontera no cierra hasta mucho después, pero no barrí
  esas longitudes.
- **El oráculo exige ASCII imprimible completo.** Si el plano de `dbbi` es binario (una clave, un
  hash), este barrido **no lo habría visto**. Es la limitación más importante de lo que acabo de hacer.
- **No apliqué la ley a `faed`** ni a la concatenación de 661.
- **No verifiqué `agda` con el decodificador** (tomé sus 63 dígitos y 26 bytes de tu documentación);
  el control positivo lo hice con `cfob`, que sí corrí de principio a fin.
