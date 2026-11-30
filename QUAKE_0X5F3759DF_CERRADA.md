# `0x5f3759df` — probada a fondo y cerrada

**Fecha:** 2026-11-10 · Tu idea, y era la mejor fundamentada del banco. **La probé entera. No abre
nada, y el cero está respaldado.**

---

## 1. Tu razonamiento, que sigue siendo bueno

| Pieza | Conexión |
|---|---|
| **"First or zero"** (#4105) | Todo hexadecimal empieza por **`0x`** — y la Fase 3 ya tuvo esa trampa exacta (`0x736B6E61…`; sin el `0x` el hash no da) |
| **El número 1** | El *fast inverse square root* calcula **1/√x**: el uno sobre algo |
| **El `half` incrustado** | `x2 = number * **0.5**` · `three**half**s = 1.5` · `i >> **1**`, que es partir por la mitad |
| **"The price is in half"** (#3923) | Y el plano de Fase 3.2: *"THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF"* |

**Tres de las piezas del autor caben dentro de una sola fórmula.** Por eso merecía probarse, y por
eso la probé entera en vez de descartarla de palabra.

---

## 2. Las cuatro formas, todas a cero

| Forma | Qué probé | Aciertos |
|---|---|---|
| **Contraseña / ingrediente** | 24 escrituras × 6 posiciones en la receta × 3 formas × 4 candados × 2 KDF = **3.480 descifrados** | **0** |
| **Máscara XOR** | contra `dbbi` y `faed` en **3 bases** (9, 9-biyectiva, 10) × 3 variantes de máscara (directa, invertida, complementada) | **0** |
| **La iteración** `magic − (i>>1)` | aplicada al entero de cada bloque, en 3 variantes de alineación | **0** |
| **Semilla de los ceros** | `random.Random(MAGIC)`, los bits de la constante como posiciones, y `MAGIC·k mod 91` — con 3, 8 y 24 ceros | **0** |
| **Oráculo AES sobre todo lo anterior** | 79 candidatos × 3 formas × 4 candados × 2 KDF = **1.896 descifrados** | **0** |

**Total: 5.376 descifrados.** Padding-ok 14 contra 7 esperados. **El control plantado aparece**, así
que el cero de los candados reales es válido.

Y nada de lo generado pasa del **56 % de imprimible** — el azar está en el 37 %.

### La constante, desglosada por si sirve de algo más adelante

```
0x5f3759df = 1.597.463.007  =  3 · 7 · 311 · 244.597   (no es primo)
31 bits: 1011111001101110101100111011111
mod 91 = 49 · mod 570 = 387 · mod 196 = 91 · mod 24 = 15 · mod 192 = 159
```

---

## 3. ⚠️ La coincidencia que medí antes de celebrarla

Al desglosarla salió que **`0x5f3759df mod 192 = 159`**, y la dualidad del bit 8 del tablero es
**15 azules / 9 amarillas** → *"159"*. Parecía señal.

**No lo es:**

| | |
|---|---|
| `159 = 6·24 + 15` | así que *"mod 192 = 159"* **ya implica** *"mod 24 = 15"*. Es **un** hecho, no dos |
| Probabilidad si la constante fuera arbitraria | 1/192 = 0,52 % |
| **Pero probé 5 módulos buscando "algo interesante"** | es **post-hoc** |
| **Simulación** con 200.000 constantes de 32 bits al azar | **el 10,5 % da alguna coincidencia de ese tipo** |

**Es ruido.** Lo dejo escrito con el número para que no resucite dentro de tres semanas.

---

## 4. 🐞 Y un fallo mío de método, que cuento porque importa

**Mi primer barrido de esta idea estaba roto.** Construí el candado de control con la receta
`479484 + matrixsumlist + ciaobellao + 8686`, pero **esa receta no estaba entre las 90 candidatas**,
así que el control nunca llegó a probarse. El barrido reportó *"0 aciertos"* y **ese cero no valía
nada**: no había forma de saber si el barrido era capaz de encontrar algo.

Lo detecté porque el propio arnés avisa (`control: NO APARECE -> arnes roto`). Lo arreglé metiendo el
control **dentro** de la lista de candidatos, y repetí.

> **Regla:** el control plantado tiene que estar **dentro del mismo barrido** que se está midiendo,
> no al lado. Si no, no es un control, es decoración.

---

## 5. Veredicto

**La idea era buena y estaba mejor fundamentada que casi todo lo que hemos probado hoy.** Tres
piezas del autor —el `0x`, el uno, el half— caben dentro de esa fórmula, y eso no es poco.

**Pero no abre nada, en ninguna de las cuatro formas, con 5.376 descifrados y control válido.**
Queda cerrada.

---

## 6. ❓ Lo que NO verifiqué

- **No probé la constante en punto flotante real** contra los valores del tablero como *valor*
  (probé la transformación de bits, no el `1/√x` resultante como número decimal).
- **No probé `0x5f375a86`**, la constante alternativa de Lomont, más allá de como contraseña suelta.
- **No probé la fórmula sobre `faed`** como semilla de inserción de ceros, solo sobre `dbbi`.
- **La conexión con "The price is in half"** sigue siendo una lectura temática: el mensaje #3923
  habla del halving de Bitcoin en el resto de la frase, y esa es la lectura simple.
