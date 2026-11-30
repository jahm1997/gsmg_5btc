# El camino del autor contra nuestras conjeturas

**Fecha:** 2026-11-10 · Escrito porque jahm1997 preguntó: *"¿estamos siguiendo las pistas del autor, o
estás atacando conjeturas?"*

**La respuesta honesta: he estado atacando una conjetura.** Y los números lo dicen sin discusión.

---

## 1. Las 32 pistas oficiales del autor, contadas

Extraídas del log del creador (`hj_docs_CREATOR-LOG.md`), filtrando las marcadas como `HINT`:

| A qué apunta la pista | Cuántas pistas |
|---|---|
| **Números primos** | **4** |
| **Otra puerta** ("another door") | **4** |
| **Yin yang** | **3** |
| Caracteres "zeroed out" | 2 |
| "Go back to the first puzzle piece" | 2 |
| La teoría del todo | 1 |
| **`p32_trailing` / el blob del final** | **0** |

**Cero.** Ninguna de las 32 pistas del autor apunta a ese candado.

---

## 2. Lo único que lo conecta, y es ambiguo

**Mensaje 2918, 2020-03-25.** Un solver pregunta si la clave privada está *"in the last ciphertext"*.
El autor responde:

> *"There must at least be something hidden in there."*

Eso es todo. **No nombra el blob, no da su salt, no dice cuál es "el último cifrado".** La nota que
dice *"(el blob de 80 bytes del final es el candidato principal)"* es **interpretación del
walkthrough**, no palabra del autor.

Y el propio walkthrough lo llama:

> *"a third, **never-noted** 80-byte blob"* · *"largely **un-noticed** by the wider community"*

**Es un objeto que alguien encontró leyendo un plano, no una puerta que el autor señalara.**

---

## 3. El camino que el autor SÍ documentó

```
  LA IMAGEN (Phase 0)  ──→  el tablero Génesis codifica gsmg.io/theseedisplanted
          │                 (192 bits, demostrado)
          ▼
  FASE 1 → FASE 2 → FASE 3 → FASE 3.2        ✅ las cuatro resueltas
          │
          ▼
  "Go back to the first puzzle piece"  ──→  sha256 del texto  ──→  SalPhaseIon
          │
          ▼
  LA SOPA:  matrixsumlist · enter · lastwordsbeforearchichoice · thispassword   ✅
            dbbi (91)  ·  faed (570)                                            ❌ ABIERTOS
          │
          ▼
  yellowblueprimes  +  yinyang   ──→   COSMIC DUALITY   ──→   la clave privada
```

**`p32_trailing` no está en ese camino. Es un desvío.**

---

## 4. Las pistas del autor, en sus palabras, por orden

| Fecha | Pista | A qué apunta |
|---|---|---|
| 2020-01-14 | *"Roses are White but often Red. **Yellow has a number and so does Blue**. Go back to the first puzzle piece"* | `yellowblueprimes` + la imagen |
| 2020-02-22 | *"Only **-41,-17** matters"* | Las coordenadas de Decentraland |
| 2020-05-21 | *"**First or zero**"* | La primera pieza es la Fase 0, la imagen |
| 2021-03-01 | *"**You are at the prime part already???**"* | Primos |
| 2021-04-01 | *"another door might be found on **{1},{4},{21}**"* | Otra puerta, con números concretos |
| 2021-12-03 | *"There is **Another D O O R**"* | Otra puerta |
| 2021-12-25/26 | *"**Prime numbers** required; some characters must be **zeroed out**"* **[ENDGAME]** | **La regla de `dbbi`/`faed`** |
| 2023-01-09 | *"At least **prime number** is very important to get any further"* | Primos |
| 2023-01-12 | *"Focussing on the **theory of everything** is also still a valid path"* | La ecuación |
| 2023-08-06 | *"**Probably the last hint:** Once you hit a **ying yang**, you'll be able to solve it **the same day**"* | **`yinyang`** |
| 2025-04-28 | *"Did anyone found **yingyang**? … when yingyang is reached, **2 hours max**"* | **`yinyang`** |

**El autor te dice dos veces, y una de ellas como "probablemente la última pista", que la puerta es
`yinyang`.** Y `yinyang` vive en `faed`.

---

## 5. Entonces, ¿qué hemos estado haciendo?

### Lo que hice hoy contra `p32_trailing`

| | |
|---|---|
| Descifrados dirigidos | 48.554 |
| Exhaustivos (texto corto, números) | 24.084.234 |
| Exhaustivos (6 cifrados nuevos) | 2.852.064 |
| Matriz completa de cifrados × vocabulario | 473.200 |
| En curso en segundo plano | 369.381.952 |
| **Aciertos** | **0** |

### El veredicto sobre ese esfuerzo

**El trabajo está bien hecho; el objetivo estaba mal elegido.**

- ✅ **Lo que vale:** los espacios quedan **cerrados**, no "probados sin suerte" — el padding-ok
  coincide con el azar al 0,5 %. Eso es conocimiento permanente y sirve para cualquier candado.
- ✅ **Lo que vale:** el oráculo reparado (dos claves crudas de 32 B) **sirve para los tres candados**.
- ❌ **Lo que no vale:** lo apunté a un blob que **el autor nunca señaló**, mientras sus 32 pistas
  apuntaban a otro sitio.

**Fuerza bruta no es seguir el rastro.** Tenías razón en preguntarlo.

---

## 6. La corrección de rumbo que propongo

### El objetivo real, según el autor: `yinyang`

Y la regla para llegar está en su pista oficial de Navidad 2021: **primos + caracteres "zeroed out"**.
Que encaja exactamente con lo que tu propio walkthrough documenta:

> *"`dbbi` y `faed` **carecen del símbolo `o` (=0)** por completo … Esto se lee como una señal de
> diseño: hay que **INSERTAR los ceros que faltan en posiciones indexadas** antes de descodificar."*

| Bloque | ¿Tiene el 0? | ¿Descifra? |
|---|---|---|
| `agda`, `cfob` | **SÍ** | ✅ |
| **`dbbi`, `faed`** | **NO** | ❌ |

**Y tu walkthrough dice que esa combinación nunca se ha probado junta:**

> *"**Zero-INSERTION at prime-indexed positions** before field-decoding `dbbi`/`faed` — **never
> combined** with the array-indexing + primes-{2,3,5,7} rule."*

### Lo que esto significa para la lista de objetivos

| # | Objetivo | Debería ser |
|---|---|---|
| 3 | `ct_p32_trailing` | **BAJAR.** El autor nunca lo señaló. 0 de 32 pistas |
| 4 | `dbbi` (91) | **SUBIR.** Pista oficial: primos + ceros |
| 5 | `faed` (570) | **SUBIR.** Ahí vive `yinyang`, la puerta que el autor señala dos veces |
| 8 | `yinyang` | **Deja de estar "bloqueada": es el objetivo que el autor marca como LA puerta** |

---

## 7. ❓ Lo que no verifiqué

- **No he leído los 32 mensajes HINT completos**, solo sus primeras 120 letras en la tabla del log.
  Puede haber matices en el texto completo.
- **No sé si el autor habló del blob final en algún mensaje NO marcado como `HINT`** (hay ~8.000
  mensajes en el log; solo filtré los `HINT`).
- **La pista `{1},{4},{21}`** no la he investigado. Es concreta y numérica, y no sé si la tocaste.
- **El tramo exhaustivo de 369 M sigue corriendo** contra `p32_trailing`. Lo dejo terminar porque ya
  está lanzado y cierra espacio, pero **no es la prioridad**.
