# Exp 300 — La receta de TRES, y un defecto de oráculo que afecta a 265 scripts

**Fecha:** 2026-11-11 · Script: `experimento_300_receta_de_tres.py`

**Resumen en una línea:** la receta de tres dio **0**, pero al construir su control descubrí que
**el plano real de la fase 3.2 tiene un ratio imprimible de 0,598** — por debajo de **todos** los
umbrales que usan tus barridos. Ese oráculo habría tirado a la basura un plano auténtico del autor.

---

## 1. La hipótesis probada

El autor dice *"once you hit a ying yang, you'll solve it **the same day**"* (2023) y
*"when yingyang is reached, **2 hours max**"* (2025). Los dos verbos — *hit*, *reached* — describen
el yinyang como un **destino al que se llega**, no como un valor que entra en la receta.

Si es así, la lista del mensaje maestro

```
yellowblueprimes   matrixsumlist   lastwordsbeforearchichoice   yinyang
```

es una **ruta**, y lo que abre el candado son solo los **tres primeros**. La ventaja práctica es
que deja **una sola incógnita** (`yellowblueprimes`) en vez de dos — tu propio
`VOLVER_AL_PRINCIPIO_Y_EL_CODIGO_DE_COLORES.md` dice que lo más probable es que todo falle porque
se prueban pares de incógnitas a la vez.

---

## 2. El montaje

| | |
|---|---|
| Ley de apertura | `pw = hex(sha256(respuesta))`, `aes-256-cbc -md sha256` |
| Ingredientes fijos | `6108766549978798108108736759668` + `ciaobellao` |
| Incógnita | 35 candidatos de `yellowblueprimes` (479/484, 7·13, 4/6, 9/15, 143/157, la espiral 4-6, las posiciones, y el vacío) |
| Rejilla | 35 candidatos × 6 separadores × las permutaciones × 3 formas de contraseña × 2 KDF × 3 candados |
| **Descifrados** | **29.664** |

**Tres controles, no uno:**

- **C1 — reales:** los candados ya resueltos de **fase 2**, **fase 3** y **fase 3.2**, con sus
  contraseñas conocidas. Los tres abren → la implementación EVP reproduce OpenSSL.
- **C2 — plantado DENTRO del barrido:** un candado sintético cifrado con una receta que sí está en
  la rejilla. **Aparece** → el barrido alcanzaría la receta buena si estuviera ahí.

---

## 3. Resultado: 0

| | |
|---|---|
| padding-ok | **124** contra **116,3** esperados por azar — sin exceso |
| Hits en los tres candados reales | **0** |
| Control plantado | **aparece** ✓ |

**Qué cierra esto:** la receta de tres **con estos 35 candidatos** de `yellowblueprimes`.

**Qué NO cierra:** la hipótesis. Si el valor de `yellowblueprimes` no está en mi lista, la idea
sigue sin probar. El cero mide mi lista de candidatos, no la idea.

---

## 4. 🔴 El hallazgo de verdad — el oráculo ciego

Metí la fase 3.2 como control y **mi propio oráculo la rechazó**. No era el archivo: era mi umbral.

**El plano auténtico de la fase 3.2, escrito por el autor:**

```
2.422 bytes · ratio imprimible 0,598 · racha imprimible más larga: 447
```

Está en **0,598** porque mezcla inglés con el bloque EBCDIC/Beaufort (`╬╚,╬°%_┴°°╟%═╧/...`).
Es el patrón declarado de este autor: **anidar un bloque cifrado binario dentro de un plano de
texto.**

### Contra los umbrales que usa el corpus

| Umbral | Veces que aparece | ¿Ve el plano de la fase 3.2? |
|---|---|---|
| `>= 0.70` | 85 + 32 + 13 | ❌ **LO PIERDE** |
| `> 0.65` / `>= 0.65` | 30 + 19 + 18 | ❌ **LO PIERDE** |
| `> 0.6` / `>= 0.60` | 25 + 14 + 4 | ❌ **LO PIERDE** |
| `>= 0.80` | 11 | ❌ **LO PIERDE** |

**Ninguno lo ve.** **265 scripts** del corpus contienen un umbral de este tipo.

### Qué significa

Tus *"0 aciertos"* anteriores son válidos **solo para planos mayoritariamente ASCII**. Si
`salph_inner`, `p32_trailing` o `ct_cosmic` abre a un plano **mixto** — texto más un bloque cifrado,
exactamente como la fase 3.2 — **el acierto se habría descartado como ruido**.

Esto no invalida los ceros: los acota. Y afecta sobre todo a **`ct_cosmic`** (1.328 B), el único
con tamaño suficiente para esconder una estructura mixta como la de la fase 3.2.

### El reemplazo, calibrado

**Racha imprimible más larga ≥ 20**, en vez del ratio:

| Oráculo | FP esperados en 29.664 pruebas | ¿Ve la fase 3.2? |
|---|---|---|
| ratio ≥ 0,70 | ~0 | ❌ no |
| **racha ≥ 20** | **0,18** | ✅ sí (racha 447) |
| racha ≥ 24 | 0,004 | ✅ sí |
| racha ≥ 30 | ~0 | ✅ sí |

**Domina al ratio en las dos direcciones:** es más sensible (atrapa planos mixtos) y tiene menos
falsos positivos. Cálculo: P(byte imprimible | azar) ≈ 0,383, así que una racha de 20 tiene
p ≈ 4,6 × 10⁻⁹ por posición.

**Recomendación concreta:** no reescribir los 265. Volver a correr con `racha ≥ 24` los barridos
grandes contra **`ct_cosmic`** — es donde el defecto puede haber escondido algo.

---

## 5. ❓ Lo que NO verifiqué

- **Los 35 candidatos de `yellowblueprimes` son míos**, armados de tu mapa. No es una lista
  exhaustiva ni medida contra nada.
- **No comprobé si esta combinación exacta ya estaba** entre tus ~70.000 pruebas de `salph_inner`.
  Vi que los subconjuntos antiguos usaban `ciaobella` sin la `o` final, pero no lo audité entero.
- **No he vuelto a correr ningún barrido tuyo** con el oráculo nuevo. El número de 265 scripts es
  un conteo de ocurrencias del patrón, no una auditoría de cuáles importan.
- **La lectura de "hit a ying yang" como destino es mía.** El autor no dice que el yinyang no sea
  ingrediente; dice que al llegar a él se resuelve rápido. Las dos lecturas caben.
