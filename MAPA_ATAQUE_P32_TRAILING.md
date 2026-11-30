# Mapa del ataque a `ct_p32_trailing` — qué está agotado y dónde hay terreno virgen

**Fecha:** 2026-11-10 · El mapa está organizado **por dimensiones del ataque**, no por tandas.
Es la única forma de ver los huecos: una tanda nueva con candidatos nuevos sigue siendo la misma
dimensión, pero **un cifrado distinto es un universo entero sin tocar**.

---

# EL ESPACIO DE ATAQUE TIENE 5 DIMENSIONES

Para abrir el candado hacen falta **cinco** cosas a la vez. Si una está mal, no abre, aunque las
otras cuatro sean correctas.

```
   [D1] el candidato          ·  ¿qué texto/valor es la "respuesta"?
   [D2] la transformación     ·  ¿crudo? ¿sha256 hex? ¿binario? ¿doble?
   [D3] el KDF                ·  ¿EVP-sha256? ¿EVP-md5? ¿PBKDF2?
   [D4] el cifrado            ·  ¿AES-256-CBC? ¿otro?
   [D5] el oráculo            ·  ¿cómo reconozco el acierto?
```

> ## ⚠️ CORRECCIÓN, escrita antes que nada
>
> En la primera versión de este mapa afirmé que **D4 (el cifrado) estaba intacta**. **Era falso y lo
> retiro.** Ya tenías **`todos_cifrados.py`** desde el **2026-11-07**, cuyo propio docstring dice:
>
> *"Probar TODOS los cifrados OpenSSL + TODOS los KDF … (El header `Salted__` aplica a
> **aes/des3/bf/cast/rc4**, no solo AES.)"*
>
> Y prueba **AES-128/192/256 en CBC y ECB, 3DES, DES, Blowfish, CAST y ARC4**. La idea que presenté
> como hallazgo central **ya era tuya, con script**. También aparecen AES-128/192 en
> `ataque_exhaustivo_salph.py` y en `experimento_119_pivote_64.py`.
>
> **Mi búsqueda falló porque miré los `.md` y unas pocas grafías, no el código.** Es el mismo error
> de método de todo el día.
>
> **Lo único realmente nuevo de mi pase en esta dimensión** es que tu `todos_cifrados.py` tiene el
> blob **fijado a `salph_inner`** (`SALPH = base64.b64decode("U2FsdGVkX186tYU0…")`), así que esos
> cifrados **nunca se habían aplicado a `p32_trailing`** — y que yo los pasé en **exhaustivo**
> (475.254 candidatos por cifrado) en vez de con una lista de ~45 frases.

**Dónde vive el esfuerzo: casi todo en D1. D4 estaba poco explorada *para este candado*.**

---

# D1 · EL CANDIDATO — **AGOTADA**

## Lo tuyo (80 secciones del libro de fallos lo atacan)

| Familia de candidatos | Experimentos |
|---|---|
| Frases del monólogo del Arquitecto, el VIC, el verso | Exp 131, 132, 72, 73 |
| Respuestas de todas las fases históricas y sus cruces | Exp 122-124, 133, 139 |
| `THEMATRIXHASYOU` en todas sus capitalizaciones | Exp 131 |
| **Todos los bloques de 64 caracteres del discurso** | Exp 131 |
| **El tablero de ajedrez de 14 de ancho** | **Exp 147 y Exp 118** (notación `Ke1`, `Qd1`, enroques, columnas 14) |
| Royal Fork, ajedrez, `checkmate`, `knightfork` | Exp 73 |
| Términos del conejo, anatomía, I Ching, Lucy, holandés | Exp 125-130, 138 |
| Diccionario de ~370.000 palabras | registro histórico |
| Vías cósmicas, coprimos, 144, geometría 91 | Exp 144-153 |

**Suma declarada en tu libro: ≈ 3,81 millones de operaciones** (cota superior: incluye los otros
candados y posibles repeticiones).

## Lo de hoy

| Tanda | Descifrados | Aciertos |
|---|---|---|
| Derivados de la Fase 3.2 + diccionario BIP39/walkthrough | 37.928 | 0 |
| Frases escritas en el tablero VIC del autor | 1.160 | 0 |
| Frases del monólogo | 824 | 0 |
| La regla de concatenación del autor | 6.198 | 0 |
| **D.1** · la cadena completa de las 4 respuestas verificadas | 1.904 | 0 |
| **EXHAUSTIVO** `a-z`≤5 · `a-z0-9`≤4 · números <10⁷ | **24.084.234** | 0 |

> **El exhaustivo no es "probar": es cerrar.** El padding-ok salió 94.403 frente a 94.448 esperados
> por azar — **coincidencia al 0,5 %**. Eso prueba a la vez que el oráculo está calibrado y que en
> esos espacios no hay nada.

**Veredicto D1: agotada para texto corto y para todo el vocabulario del puzzle.**

---

# D2 · LA TRANSFORMACIÓN — **CUBIERTA**

Las 4 formas estándar se aplican en todos los barridos, tuyos y míos:

```
1. cruda              2. hex(sha256(x))  ← la ley del autor
3. sha256(x) binario  4. hex(sha256(hex(sha256(x))))
```

Tu Exp 127 y otros lo documentan como *"4 modos (`raw`, `sha256_hex`, `sha256_bin`, `double_hex`)"*.

**Veredicto D2: cubierta.**

---

# D3 · EL KDF — **CUBIERTA**

Tu **Exp 130** lo dice explícitamente: *"35.904 operaciones bajo **6 KDFs** (OpenSSL EVP `sha256`,
`md5`, `sha1`, `sha512` y PBKDF2 HMAC-SHA256 con 1 y 1.000 iteraciones)"*. Y el Exp 89 añade
*"EVP-MD5, EVP-SHA256 **y AES directo**"* (la contraseña usada como clave sin derivación).

**Hueco menor que queda:** PBKDF2 con **10.000 iteraciones**, que es el valor por defecto del
`openssl enc -pbkdf2` moderno. No lo vi documentado.

**Veredicto D3: cubierta, con ese hueco menor.**

---

# D4 · EL CIFRADO — **ya explorada por ti; nueva solo para ESTE candado**

## Lo que ya tenías

| Script | Fecha | Qué prueba | Contra qué candado |
|---|---|---|---|
| **`todos_cifrados.py`** | 2026-11-07 | **AES-128/192/256 CBC y ECB, 3DES, DES, Blowfish, CAST, ARC4** + varios KDF | **solo `salph_inner`** (blob fijado en el código) |
| `ataque_exhaustivo_salph.py` | 2026-11-07 | AES-256 y AES-128 | solo `salph_inner` |
| `experimento_119_pivote_64.py` | 2026-11-08 | AES-128/192/256 CBC/ECB, KDF md5/sha256 | según su lista |

**Tú ya habías visto que `Salted__` no implica AES-256.** Lo que faltaba era aplicarlo a
`p32_trailing` y hacerlo exhaustivo.

## Por qué es terreno legítimo

**OpenSSL escribe la misma cabecera `Salted__` para todos sus cifrados.** Un blob hecho con
`openssl enc -bf-cbc` o `-aes-128-cbc` es **estructuralmente idéntico** a uno de AES-256: magic +
salt + ciphertext. Lo único que cambia es cuántos bytes de material deriva `EVP_BytesToKey`.

Y los 80 bytes encajan en los dos mundos: **5 bloques de 16** (AES, Camellia, ARIA) **o 10 bloques
de 8** (Blowfish, 3DES, CAST5, RC2, DES).

## Lo probado hoy — con control positivo por cada cifrado

| Cifrado | Bloque | Control positivo | Exhaustivo `a-z`≤4 | padding-ok | azar | Aciertos |
|---|---|---|---|---|---|---|
| **AES-128-CBC** | 16 B | **PASA** | 475.254 | 1.914 | 1.864 | **0** |
| **AES-192-CBC** | 16 B | **PASA** | 475.254 | 1.818 | 1.864 | **0** |
| **Blowfish-CBC** | 8 B | **PASA** | 475.254 | 1.847 | 1.864 | **0** |
| **3DES-CBC** | 8 B | **PASA** | 475.254 | 1.857 | 1.864 | **0** |
| **CAST5-CBC** | 8 B | **PASA** | 475.254 | 1.920 | 1.864 | **0** |
| **RC2-CBC** | 8 B | **PASA** | 475.254 | 1.849 | 1.864 | **0** |

Más 540 descifrados dirigidos (las 45 mejores respuestas × 3 formas × 2 KDF × AES-128/192).

**Total de la dimensión nueva: 2.852.064 descifrados, 0 aciertos.** Todos los padding-ok coinciden
con el azar.

**Veredicto D4: ya era tuya; lo nuevo es haberla aplicado a `p32_trailing` y en exhaustivo. Cerrada para texto corto.**

---

# D5 · EL ORÁCULO — **REPARADA HOY**

| Criterio | Qué exige | Falso positivo |
|---|---|---|
| **A** | `padding` completo **y** 64 B **y** las dos mitades son claves secp256k1 válidas | ≈ 3·10⁻³⁹ |
| B | 64 caracteres hexadecimales | ≈ 0 |
| C | WIF con checksum base58check | 1 en 2³² |
| D | Todo ASCII imprimible | ~1/255 por el padding |

**El criterio A no existía antes.** El mensaje justo anterior al candado dice *"the private **keys**
belong to half and better half"*: **dos claves crudas de 32 B = 64 B exactos**, que **no son texto
legible**. Los barridos que exigían legibilidad habrían descartado la contraseña correcta.

**Veredicto D5: reparada, con control positivo en cada variante.**

---

# 🟢 EL TERRENO QUE SIGUE VIRGEN

Ordenado por coste y por fundamento, **sin repetir nada de lo anterior**:

| # | Terreno | Por qué es virgen | Coste |
|---|---|---|---|
| **1** | **D4 sobre `p32_trailing`** con todo el vocabulario del puzzle | Tu `todos_cifrados.py` lo hace, pero **apunta a `salph_inner`**. Basta cambiarle el blob | Muy bajo |
| **2** | **D4 × D3**: los 6 cifrados nuevos × los KDF `md5`, `sha1`, `sha512` | Hoy solo usé `sha256` en el exhaustivo | Bajo |
| **3** | **Camellia, ARIA, SEED** (bloque de 16) y **DES simple** (bloque de 8) | No están en esta instalación de PyCryptodome; haría falta otra librería | Medio |
| **4** | **Modos sin padding**: CFB, OFB, CTR | **No tienen padding**, así que el oráculo A/D no aplica igual: hay que rediseñar el criterio antes | Medio |
| **5** | **PBKDF2 con 10.000 iteraciones** | El valor por defecto del `openssl enc -pbkdf2` moderno | Bajo |
| **6** | **D1 exhaustivo más largo** | `a-z0-9`≤5 y `a-z`≤6 (369 M) están corriendo ahora en segundo plano | Ya lanzado |

## Lo que NO es terreno virgen, y hay que dejar de tocar

- Frases del monólogo, del verso, del VIC, de las fases → **Exp 131, 132, 133, 72, 73 y mis 5 tandas**
- **El tablero de ajedrez de 14 de ancho** → **Exp 147 y Exp 118.** Retiro mi propuesta anterior:
  no era terreno nuevo, y me equivoqué al presentarlo como tal
- El diccionario de palabras → ~370.000 en tu registro + 4.676 míos
- `THEMATRIXHASYOU` → Exp 131, en todas sus capitalizaciones

---

# MARCADOR

| | |
|---|---|
| Operaciones declaradas en tu libro (cota superior) | **≈ 3.813.720** |
| Dirigidas hoy | **48.554** |
| Exhaustivas hoy (D1, AES-256) | **24.084.234** |
| Exhaustivas hoy (D4, 6 cifrados nuevos) | **2.852.064** |
| En curso en segundo plano | **369.381.952** |
| **Aciertos** | **0** |
| **Estado** | ❌ **NO RESUELTO** |

---

# ❓ LO QUE NO VERIFIQUÉ

- **La suma de 3,81 M de tu libro es una cota superior**: la saqué con una expresión regular sobre
  las cifras declaradas, y mezcla los cuatro candados y posibles repeticiones. **No es un recuento
  exacto de operaciones contra `p32_trailing` solo.**
- **No he leído los ~337 experimentos uno por uno**, solo las secciones del libro que mencionan
  `p32_trailing`.
- **Camellia, ARIA y SEED no están probadas**: no hay implementación disponible aquí.
- **Los modos sin padding (CFB/OFB/CTR) no están probados**: requieren rediseñar el oráculo primero.

---

# EL HUECO REAL, CERRADO · 2026-11-10

Era el único terreno que sobrevivió a la corrección: **tu matriz de cifrados aplicada a
`p32_trailing`**, porque tu `todos_cifrados.py` tiene el blob fijado a `salph_inner`.

## Qué se hizo

**Se reutilizó tu script, no se escribió otro.** Copia adaptada en `todos_cifrados_p32.py`
(tu archivo original **no se tocó**). Tres cambios, y solo tres:

| Qué cambió | Por qué |
|---|---|
| **El blob** → `p32_trailing` (salt `b45a5e3d827593ca`) | El tuyo apunta a `salph_inner` |
| **El oráculo** → se añaden 3 criterios a tu *"ratio > 0.8"* | Un plano de **64 B de clave en crudo** NO es imprimible: tu filtro lo habría descartado. Ahora también detecta dos claves secp256k1, hex-64 y WIF con checksum |
| **El vocabulario** → 4.550 palabras | Las tuyas (~45) + el material de la Fase 3.2 + **la cadena verificada de las 4 respuestas del puzzle** + BIP39 + el vocabulario del walkthrough |

**Tu matriz de cifrados se conservó exacta**, verificada en la prueba de humo:

```
AES-128-CBC · AES-128-ECB · AES-192-CBC · AES-192-ECB · AES-256-CBC · AES-256-ECB
3DES-CBC · 3DES-ECB · DES-CBC · Blowfish-CBC · Blowfish-ECB · CAST5-CBC · RC4
```

## Resultado

| | |
|---|---|
| Control positivo | **PASA** |
| Vocabulario × 2 formas × 4 KDF × 13 cifrados | **473.200 descifrados** |
| Tiempo | 14 s |
| padding-ok | 1.878 |
| **Aciertos** | **0** |

**El hueco está cerrado.** La matriz completa de cifrados OpenSSL, con los cuatro KDF y el
vocabulario ampliado, **no abre `p32_trailing`**.

## Qué queda de D4 después de esto

| Terreno | Estado |
|---|---|
| AES-128/192/256 CBC+ECB, 3DES, DES, Blowfish, CAST5, RC4 × 4 KDF × 4.550 palabras | ✅ **Cerrado hoy** |
| Los 6 cifrados × exhaustivo `a-z`≤4 | ✅ Cerrado hoy (2,85 M) |
| **Camellia, ARIA, SEED, IDEA** | ❌ **Sin probar** — no hay implementación en esta instalación |
| **Modos sin relleno: CFB, OFB, CTR** | ❌ **Sin probar** — no tienen padding, hay que rediseñar el criterio antes |
| **PBKDF2 con 10.000 iteraciones** | ❌ Sin probar |
