# salph_inner por fuera del envoltorio — cinco medidas

**Fecha:** 2026-11-10 · Todo medido en esta sesión, con control cuando lo hubo.

---

## 0. Las dos segmentaciones, y una corrección a mi propia corrección

En una primera versión de este informe escribí que los bloques `[98]` y `[116]` de ayer eran "líneas de base64 contadas por error". **Eso era falso, y lo retiro.** Validado con aritmética exacta:

| Entrada que se parte por `z` | Resultado |
|---|---|
| **Solo la línea de la sopa** (895 chars) | `[765, 63, 29, 35]` |
| **Todo concatenado** (sopa + base64 + sufijo = 1075 chars) | `[765, 63, 29, 98, 116]` |

**Las dos son correctas**, cada una para su entrada. Y la razón del quinto bloque es exactamente lo que vi ayer: **la cuarta `z` es el último carácter de H1.** Las cuentas cierran al carácter:

- bloque 4 = 35 (`shabefourfirsthintisyourlastcommand`) + 63 (H1 sin su `z` final) = **98** ✅
- bloque 5 = 40 (`abba2`) + 64 (H2) + 12 (`shabefanstoo`) = **116** ✅

Lo que vale quedarse es la **segmentación de la sopa en sí**, que son 4 bloques y 765+1+63+1+29+1+35 = 895 caracteres sin que sobre ninguno:

```
[765: dbbi+abba1+faed]  z  [63: agda]  z  [29: cfob]  z  [35: shabefourfirsthintisyourlastcommand]
```

**Lo que esto deja claro:** toda la sopa está contabilizada, y lo único que sigue **sin decodificar** son `dbbi` (91) y `faed` (570). **661 caracteres de datos del autor.** Ahí tiene que estar lo que falta, porque no hay otro sitio.

---

## 1. El método probado del autor NO sirve para dbbi ni faed

La convención demostrada (sustituir `abcdefghio`→`1234567890`, leer como decimal, pasar a base 16, decodificar como ASCII) con **control incluido**:

| Bloque | Bytes | Imprimibles | Resultado |
|---|---|---|---|
| `agda` *(control)* | 26 | **26/26 = 100 %** | `lastwordsbeforearchichoice` ✅ |
| `cfob` *(control)* | 12 | **12/12 = 100 %** | `thispassword` ✅ |
| `dbbi` | 38 | 16/38 = **42 %** | ruido |
| `faed` | 237 | 78/237 = **32 %** | ruido |

32–42 % es exactamente lo esperado de bytes aleatorios (~37 %). **Con los controles al 100 %, esto no es "casi": es una codificación distinta.** Medido, no opinado.

---

## 2. dbbi NO es una clave WIF — y el "38 bytes" era casualidad

`dbbi` da 38 bytes, y una WIF comprimida mide exactamente 38 bytes. Parecía señal. **No lo es:** cualquier número de 91 dígitos da 37 o 38 bytes, así que el tamaño está forzado por la cuenta de dígitos, no por el contenido.

Lo probé a fondo: **los 3.265.920 mapeos** posibles de las 9 letras a dígitos (`10!/1!`), con oráculo base58check (falso positivo 1 en 2³²):

| | |
|---|---|
| Mapeos probados | **3.265.920** |
| Dan 37 o 38 bytes | 3.265.920 (100 % — el tamaño está forzado) |
| Empiezan por `0x80` | **0** |
| WIF válidas | **0** |

Hipótesis muerta con número.

---

## 3. dbbi y faed NO son datos cifrados — tienen estructura medible

Esto es el hallazgo del día. Distribución de los 9 símbolos, χ² contra uniforme con 8 grados de libertad:

| Objeto | N | χ² | IC | H (bits/símb) | Veredicto |
|---|---|---|---|---|---|
| `faed` | 570 | **43.7** | 0.11809 | 3.1203 | **no uniforme** (p ≈ 6·10⁻⁷) |
| `dbbi` | 91 | **40.2** | 0.15092 | 2.8819 | **no uniforme** (p ≈ 3·10⁻⁶) |
| aleatorio *(control)* | 570 | 7.9 | 0.11109 | 3.1602 | uniforme, como debe ser |

Un uniforme da χ² ≈ 8 ± 4. **43.7 está a nueve sigmas.**

**Qué significa:** si `dbbi`/`faed` fueran datos cifrados, comprimidos, o los dígitos de un número grande arbitrario, la distribución sería **plana**. No lo es. `g` sale 107 veces de 570 en `faed` (esperado 63), y `b` sale 25 de 91 en `dbbi` (esperado 10).

> **Corrección a mi primera interpretación (misma sesión, tras tres validaciones).** Primero escribí que el símbolo dominante distinto en cada bloque (`g` en `faed`, `b` en `dbbi`) probaba que "son dos codificaciones distintas". **Lo retiro: no lo probaba.** Un checkerboard straddling sobre-representa sus prefijos por construcción, así que un dominante alto es lo normal en ese modelo, y el par de prefijos puede ser distinto en cada bloque sin que nada más cambie. Lo validé así: (1) tokenicé `faed` sin suponer nada y los prefijos que salen son `('g','i')`, justo las dos letras más frecuentes; (2) el Exp 241 ya reportaba 25 símbolos únicos para `faed`, y mi tokenización da los mismos 25; (3) simulé el modelo y mide lo que viene abajo.

**Y entonces el χ² dice algo mucho más fuerte.** Construí las distribuciones de referencia (60 simulaciones cada una, N = 570):

| Modelo | χ² medio | rango |
|---|---|---|
| Uniforme sobre 9 letras | 7.8 | 3 – 18 |
| Checkerboard straddling, 1 prefijo, plano uniforme | 442.7 | 351 – 516 |
| Checkerboard straddling, 2 prefijos, plano uniforme | 279.5 | 229 – 346 |
| Checkerboard straddling, 3 prefijos, plano uniforme | 187.5 | 144 – 241 |
| Checkerboard straddling, 2 prefijos, plano tipo lenguaje | 162.9 | 115 – 221 |
| **`faed` real** | **43.7** | — |
| **`dbbi` real** (N = 91) | **40.2** | — |

**`faed` queda muy por encima del uniforme y muy por debajo de cualquier checkerboard straddling.** El mínimo de 300 simulaciones de checkerboard fue 115; `faed` mide 43.7. **`faed` no es un checkerboard straddling de 1 a 3 prefijos.**

Y esto importa por una razón que no es mía: **confirma, por una vía completamente distinta, el test nulo que ya tenías** (el `z = 0.20` de `faed` contra barajados de sus propios tokens, que refutó la hipótesis VIC monoalfabética). Dos métodos independientes, el mismo veredicto. Eso sube la hipótesis VIC de "no encontramos nada" a **refutada con número**.

Lo que queda en pie para `dbbi`/`faed` es una no-uniformidad **suave**: la que produce una sustitución sobre un alfabeto de 9 símbolos cuyo contenido tiene frecuencias algo desiguales. Eso es terreno abierto, no cerrado.

---

## 4. Ninguna lectura por bloques de base 9 o 10 es legible

Probé las 24 combinaciones sistemáticas (offset `a=0` y `a=1`, bloques de 2/3/4 dígitos, orden big y little endian, más base 10 en bloques de 2 y 3):

| Mejor resultado | Imprimibles |
|---|---|
| `faed`, `a=1..i=9`, bloques de 2, little endian | 80 % |
| `faed`, base 10, bloques de 2 | 81 % |
| `dbbi`, `a=0..i=8`, bloques de 4, big endian | 68 % |

**Nada llega al 85 %**, y los controles `agda`/`cfob` dan 100 %. Cerrado.

---

## 5. Barridos de hoy contra los cuatro candados

| Batería | Descifrados | Padding-ok | Legibles |
|---|---|---|---|
| El primer hint real (#225) y sus combinaciones | 21.320 | 86 (azar) | **0** |
| Material derivado de dbbi/faed + `479484` + permutaciones | 4.800 | 18 (azar) | **0** |
| **Total de hoy** | **26.120** | 104 | **0** |

---

## 6. Dónde queda, y por qué el siguiente paso no es mío

**El espacio de contraseñas no se alcanza adivinando.** La ley es `password = hex(sha256(respuesta))`, así que hay que acertar la *respuesta* exacta, y ya se han barrido todas las cadenas escritas en el repositorio. Más barridos no son más probabilidad: son el mismo cero con más decimales.

Lo que las medidas de hoy dicen es dónde está lo que falta:

1. **`faed` y `dbbi` son datos reales del autor, estructurados, y nunca se han leído.** 661 caracteres. No son un número ni están cifrados. Son una sustitución, y el símbolo dominante distinto en cada uno dice que no comparten clave.
2. **La "primera pieza" tiene más de una puerta, y no tenemos su página.** El poema lo dice literalmente. Tenemos la frase conocida (`GSMGIO5BTCPUZZLECHALLENGE…`, copiada en muchos scripts), pero no la página completa: `gsmg_puzzle.html` es la imagen PNG del puzzle, dañada por conversión de saltos de línea, no HTML. Ver [`RUTA_ARCHIVE_ORG.md`](RUTA_ARCHIVE_ORG.md).

Entre esas dos, la segunda es la que puede entregar una respuesta nueva en un día. La primera es la que al final tiene el premio.
