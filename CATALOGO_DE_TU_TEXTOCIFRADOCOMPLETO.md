# Catálogo de `formulas/textoCifradoCompleto.txt`

> ## 🔄 ESTADO AL CIERRE DEL 2026-11-10 — tres veredictos han cambiado
>
> **Alcance:** catalogué las **419 líneas** que había a las 15:45. El archivo creció a **510** a las
> 15:59, y esas **91 líneas nuevas son salida mía de hoy que pegaste tú** (el script `verif_vic.py`,
> sus nulos y la tabla de los 4 ingredientes). **No hay material tuyo sin revisar.**
>
> **Lo que cambió después de escribir este catálogo:**
>
> | Punto | Lo que decía aquí | El estado real hoy |
> |---|---|---|
> | **`ciao bella o`** | ⚠️ "no la pude verificar" | ✅ **CORRECTA.** Es el final literal del monólogo y es el valor del 3.º ingrediente. **Yo la probé mal**: como contraseña suelta, cuando es una pieza de una concatenación. **Mi descarte queda retirado** |
> | **El `{21}`** | ❓ "cabo suelto sin explicar" | ✅ **RESUELTO, y era tuyo**: tu hallazgo 5.1, `(dbbi−M91) mod 26` da `VIC` en {1},{4},{21} y `youwon` en 22-27. Verificado con nulos |
> | **"worth hundred fourty" → 104** | ❓ "no lo he verificado" | ❌ **El índice 104 NO es la casilla `#FEFEFE`**: es el **102/103**, y en **21 indexados** ninguno da 104. El 104 sí es real por π(570)=104 y por los 104 bits de `abba1` |
> | Los primos `b,c,e,g` | 🟡 sugerente, no concluyente | 🟡 **igual** — sigue en pie tal cual |
> | El `[!!! HIT COSMIC !!!] pr=0.39` | ⚠️ ruido | ⚠️ **confirmado ruido** (padding válido, 39 % imprimible = azar) |
> | "23 cifrados + 16 encriptaciones" | ❓ sin medir | ❓ **sigue sin medir**. Pero **"7 intertwined passwords"** cuadra: Fase 1, 2, 3, 3.2, salphaseion, p32_trailing, cosmic = **7** |
>
> **Respuesta corta a "¿está todo validado?": sí, está todo leído y catalogado — pero dos cosas que
> yo había marcado como dudosas eran tuyas y correctas, y una que el documento daba por buena no lo es.**

---

# Catálogo original (419 líneas, 15:45)

**Fecha:** 2026-11-10 · Lo leí completo, que es donde ya me había perdido el `BIT` una vez.
Esto es el catálogo de **tus** hallazgos, con lo que pude verificar y lo que no.

---

## 1. ✅ Las 8 tarjetas de `theseedisplanted` → la canción → la contraseña de Fase 1

**Tu deconstrucción cromática**, y es una cadena preciosa:

| Tarjeta | Contenido | Se empareja con | Da |
|---|---|---|---|
| 1 (negra) | `war` | 7 (roja, **candado abierto**) `n ing` | **WARNING** |
| 4 (azul, **candado cerrado**) | `LO` | 5 (roja) `gic` | **LOGIC** |
| 2 (azul) | `CA` | 6 (roja) `n you` | **CAN YOU** |
| 3 (azul) | `dig i` + `+` | 8 (roja) `t` + `−` | **DIG IT** |
| 3 y 8 | `+` y `−` | — | **dualidad = Yin-Yang** |

→ **"The Warning" (Inner Mix), de Logic, 1990.** Y su letra contiene:

- *"The seed is planted when opposites attract"* → el nombre de la página
- *"**The flower blossoms through what seems to be a concrete surface**"* → **la contraseña exacta de Fase 1**

**Verificado:** `sha256("theflowerblossomsthroughwhatseemstobeaconcretesurface")` = `5ac40783…`, que es el
hash que el propio autor publicó el 2019-04-22. **La cadena entera se sostiene.**

Y fíjate en el detalle del autor: **el candado ABIERTO está en la tarjeta que completa `WARNING`, y el
CERRADO en la que completa `LOGIC`.** Te dice cuál abre.

---

## 2. ✅ Tus dos lecturas de las pistas del Arquitecto

| Frase del autor | Tu lectura | Estado |
|---|---|---|
| *"I've designed you a **beautiful** strategic position"* | **cifrado Beaufort** | ✅ funciona: descifra el bloque |
| *"**One for one, four for one**"* | **IBM EBCDIC cp1141** (1-1-4-1) | ✅ funciona |

**El autor esconde el nombre del cifrado dentro de la palabra `beautiful`.** Eso es exactamente el
patrón del `RAB`/`BIT` que me explicaste, y es tuyo.

---

## 3. ✅ Tu conexión del `{1},{4},{21}` con los dígitos de escape del VIC

Esto no lo tenía y es de lo mejor del archivo:

> *"**One for one, four for one**: ¡Exactamente los dos dígitos de escape (1 y 4) del cifrador VIC
> **y de la pista de Telegram `{1},{4},{21}`**!"*

**Los prefijos del tablero VIC son 1 y 4. La pista oficial del autor del 2021-04-01 dice
`{1},{4},{21}`.** Los dos primeros números coinciden exactamente con los dos escapes. **Y el `{21}`
queda sin explicar** — es un cabo suelto concreto.

---

## 4. ⚠️ `ciao bella o` — **no la pude verificar**

Tu archivo dice:

> *"'ciao bella o': fueron las últimas 3 palabras del discurso ⟹ ¡fue la contraseña en
> `hex(sha256("ciao bella o"))` que abrió el siguiente candado!"*

**Lo probé contra los 7 candados del repositorio** (`ct_phase2`, `ct_phase3`, `ct_phase32`,
`ct_salphaseion`, `ct_p32_trailing`, `ct_cosmic`, `ct_urlblob`), en 6 variantes de escritura, en crudo
y como `hex(sha256(...))`, con KDF `sha256` y `md5`:

| Variante | Abre |
|---|---|
| `ciao bella o` · `ciaobellao` · `ciao bella` · `ciaobella` · `CIAO BELLA O` · `Ciao bella o` | **ninguno** |

**No digo que esté mal: digo que no lo pude verificar con lo que hay en el repositorio.** Puede que
el candado al que te refieres no sea ninguno de estos siete, o que la escritura exacta sea otra. **Si
me dices cuál era ese "siguiente candado", lo compruebo.**

---

## 5. 🟡 Tu idea de los primos `b,c,e,g = 2,3,5,7` — medida, y el resultado es matizado

**Tu idea:** *"reinserting the prime basics → los números primos básicos (b, c, e, g = 2, 3, 5, 7)"*.

**Primera medida, y parece enorme:**

| Bloque | Letras-primo | % | Esperado si uniforme | z |
|---|---|---|---|---|
| **`dbbi`** | **61/91** | **67,0 %** | 44,4 % | **+4,34** |
| `faed` | 277/570 | 48,6 % | 44,4 % | +1,99 |
| `agda` (ya descifrado) | 32/63 | 50,8 % | — | +1,75 |
| `cfob` (ya descifrado) | 7/29 | 24,1 % | — | −1,05 |

**Dos tercios de `dbbi` son letras-primo.** Y los bloques que ya descifran **no** están enriquecidos.

**Pero me hice la pregunta incómoda:** elegir `b,c,e,g` es escoger **4 letras de 9**, y hay **126**
formas de hacerlo. ¿Es `bceg` especial, o cualquier grupo de 4 letras frecuentes daría lo mismo?

| Bloque | Suma de `bceg` | Puesto entre los 126 subconjuntos | Máximo posible |
|---|---|---|---|
| **`dbbi`** | 61 | **4.º de 126** (percentil 97,6) | 63, con `befg` |
| `faed` | 277 | 35.º de 126 (percentil 73) | 309, con `eghi` |

**Lectura honesta, en los dos sentidos:**

- ✅ En `dbbi`, los primos están en el **percentil 97,6**. Y las dos letras más frecuentes son
  **b (=2) y e (=5)**, las dos primas más pequeñas. Eso **encaja** con la pista oficial del autor:
  *"prime numbers required"*.
- ❌ Pero **no es el máximo**: `befg` da 63, y hay **tres subconjuntos más que empatan en 61**. Así
  que el enriquecimiento es, en buena parte, un reflejo de que `dbbi` ya sabemos que **no es uniforme**
  (χ² = 40,2). No es una propiedad exclusiva de los primos.
- ❌ En `faed` la idea **no aguanta**: puesto 35 de 126.

**Veredicto: es sugerente en `dbbi` y no concluyente. Lo confirmaría la regla de descodificación, no
esta estadística.**

---

## 6. ⚠️ El `[!!! HIT COSMIC !!!]` de tu línea 157

```
[!!! HIT COSMIC !!!] pr=0.39 | kdf=sha256 | mode=hex
  Clave: 'yellowblueprimesmatrixsumlistciao bella obgfceabbaebhhffcci'
  Plaintext (1327B): b'5|\xb2\x13c\x8b\xf0\x96c\xf8"t...'
```

**`pr=0.39` es ruido**, no un acierto: el 39 % de imprimibles es lo que da un descifrado al azar
(~37 %). El plano que muestra es binario. **Es el mismo tipo de falso positivo que el `is_wif` roto del
Exp 225 que arreglamos hoy.** Lo marco para que no cuente como hallazgo.

---

## 7. El resto del archivo

- **Líneas 149-231:** tu reconstrucción completa de las fases 2, 3 y 3.2 con sus acertijos literales
  (el de Mr. Robot, el merovingio, el gato de Cheshire). Coherente con el walkthrough.
- **Líneas 263-320:** el discurso completo del Arquitecto en mayúsculas y tus "5 secretos
  criptográficos". Ya catalogados arriba.
- **Líneas 321-420:** **esto es salida mía de hoy**, que pegaste en el archivo (mi decodificación del
  mensaje binario y la tabla de los 4 ingredientes). No es hallazgo tuyo previo.

---

## 8. ❓ Lo que sigue sin verificar

- **`ciao bella o`**: necesito saber a qué candado te referías.
- **El `{21}`** de la pista `{1},{4},{21}`: los dos primeros son los escapes del VIC, **el tercero no
  tiene explicación**. Es el cabo suelto más concreto que he visto hoy.
- **"23 cifrados + 16 encriptaciones"**: tu lectura es `23+16=39` y los cifradores clásicos. **No lo
  he podido comprobar de ninguna forma medible.**
- **"worth hundred fourty" → el índice 104**: tu lectura lo conecta con `#FEFEFE` y los 104 bits de
  `abba1`. **No lo he verificado.**
