# La capa nativa del tablero (70×70) y la reapertura de `yellowblueprimes`

**Fecha:** 2026-11-10 · Todo re-derivado desde los píxeles de `puzzle.png`, nada citado de documentos previos.

---

## 1. La resolución nativa del tablero NO es 14×14 — es 70×70

Primero localicé el borde real del tablero: la imagen mide 1048×1556, y el tablero ocupa **1048×1047** (debajo empieza la zona de texto). Luego probé a qué resolución el tablero es un mosaico perfecto de celdas de color sólido:

| Resolución | Celdas NO uniformes |
|---|---|
| 14×14 | 7 / 196 |
| 28×28 | 19 / 784 |
| 56×56 | 38 / 3136 |
| **70×70** | **0 / 4900** ✅ |
| 84×84 | 42 / 7056 |

**La retícula nativa es 70×70: exactamente 5×5 sub-celdas por cada celda del tablero 14×14.**

Esto descarta la hipótesis de 28×28 que me había parecido al ampliar el centro: el conejo no está en media celda, está en **quintos de celda**.

---

## 2. Qué hay en esa capa: exactamente 37 sub-celdas

Comparando cada una de las 4.900 sub-celdas con su celda madre:

- **Azul:** 375 = 15 × 25 → réplica perfecta, cero anomalías.
- **Amarillo:** 225 = 9 × 25 → réplica perfecta, cero anomalías.
- **`#FEFEFE`:** 25 = 1 × 25 → **réplica perfecta.**
- **Blanco / Negro:** **37 sub-celdas** pasan de blanco a negro. Ninguna al revés.

Las 37 caen dentro de un único rectángulo (filas 30–42, columnas 32–45) y afectan a **7 celdas madre**: `(6,6) (6,7) (7,6) (7,7) (7,8) (7,9) (8,6)` — pasos de espiral 192, 195, 193, 194, 187, 172, 184.

Mapa de la capa (`X` = sub-celda volteada a negro):

```
f30 ...X.X.......#
f31 ..X.X.X......#
f32 ..X.X.X......#
f33 ..X.X.X......#
f34 .X....X......#
f35 X......XXX....
f36 X..X......X.XX
f37 X..X.......X.X
f38 X..........XXX
f39 .XX.....XX...X
f40 ...###########
f41 ..X###########
f42 ..X###########
```

---

## 3. Veredicto honesto: la capa es DIBUJO, no datos

Al desglosar las 37 por celda madre, los patrones 5×5 son **trazos continuos que cruzan los bordes de celda**: un palo vertical que baja de `(7,8)` a `(7,9)`, las dos orejas en `(6,7)` y `(7,7)`, el contorno del lomo en `(7,6)`. Eso es la firma de una curva dibujada, no de un dato por celda.

Lo probé además de la única forma que vale: generé 110 candidatos desde esa capa — los 7 conteos (`4,2,9,4,6,3,9`, suma 37) en orden de espiral, inverso, row-major y col-major, como dígitos y como letras `a..i`; el bitmap del rectángulo como bits y como hex; la máscara 70×70 completa; y todas esas cadenas combinadas con `matrixsumlist` y `thispassword`. **1.760 descifrados contra `salph_inner`, `p32_trailing`, `urlblob` y `cosmic`, bajo la ley `shabef`: 0 hits.**

**Pero esto NO fue un callejón sin salida.** Deja dos resultados firmes:

1. **El conejo no corrompe la capa de datos.** Las 24 celdas de color y `#FEFEFE` están intactas al 100 % a resolución nativa. Lo único que el conejo toca son 7 celdas blancas/negras.
2. **Queda fijada la forma correcta de leer el tablero: por mayoría de las 25 sub-celdas.** Eso explica por qué tu `86/86` y tu valor de `matrixsumlist` son correctos y por qué un muestreo de píxel central los rompe (el píxel central de `(7,6)` cae sobre el contorno del conejo). Tus dos resultados quedan blindados con el método bueno.
3. **`#FEFEFE` sí es dato, el conejo es pintura.** `#FEFEFE` ocupa sus 25 sub-celdas de forma perfecta: fue puesto en la capa de datos a propósito. El conejo se pintó encima. Son dos cosas de naturaleza distinta y hasta hoy se trataban igual.

---

## 4. `yellowblueprimes` reabierto y derivado desde cero

Lo primero: **`formula_6` está mal**. Tiene `YELLOW_PRIMES = [5,19]` y `BLUE_PRIMES = [2,3,7,11,13,17,23]` escritos a mano — 9 primos, cuando el tablero tiene 15 azules y 9 amarillas. No deriva nada del tablero.

Derivación correcta, a resolución nativa. Las 24 celdas de color están en los pasos de espiral 7, 15, 23, …, 191 (el 8º bit de cada carácter de la URL). Su secuencia es:

```
espiral : B B B B Y B B B Y Y B B B B Y B B Y Y B Y Y B Y
paridad : B B B B Y B B B Y Y B B B B Y B B Y Y B Y Y B Y   ← paridad ASCII de "gsmg.io/theseedisplanted"
IDÉNTICAS: True  (24/24)
```

Asignando a cada celda de color el primo que le toca por su índice en la espiral (1º→2, 2º→3, …, 24º→89):

| | Primos | Suma |
|---|---|---|
| **Amarillos (9)** | 11, 23, 29, 47, 61, 67, 73, 79, 89 | **479** |
| **Azules (15)** | 2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83 | **484** |
| Total | los 24 primeros primos | 963 |

*(Nota de coherencia: 479 y 484 son exactamente los números que ya aparecen en la salida de `formula_18`. O sea, el proyecto ya tenía esta partición correcta en algún sitio, pero `formula_6` y `ESTADO_SALPH_INNER.md` publican otras dos versiones incompatibles. Este es el valor derivado de los píxeles.)*

Probé 72 composiciones (concatenación amarillo‖azul y azul‖amarillo, con y sin separador, las sumas `479484`/`484479`/`963`, la secuencia como bits en ambas polaridades, su valor decimal y hex, y cada una encadenada con `matrixsumlist` y `lastwordsbeforearchichoice`): **1.152 descifrados, 0 hits.**

---

## 5. Dónde queda el marcador

| | Estado |
|---|---|
| Capa 0 — tablero Génesis | **Resuelta y blindada.** 192/192 bits de la URL + método de lectura correcto (mayoría sobre 25 sub-celdas) |
| Capa 0b — capa nativa 70×70 | **Cerrada hoy.** Son 37 sub-celdas de dibujo del conejo; no portan mensaje |
| Capa 1 — etiquetas SalPhaseIon | **Resuelta.** `matrixsumlist`, `lastwordsbeforearchichoice`, `thispassword`, `enter` |
| Capa 2 — `yellowblueprimes` | **Abierta, pero ahora con la partición correcta derivada de píxeles** (479 / 484). Falta la regla de composición |
| Capa 2 — `yinyang` | **Abierta.** Vive dentro de `salph_inner` |
| Capa 3 — los candados | **Cerrados** |

---

## 6. Lo próximo

La partición amarillo/azul ya no es la incógnita: está derivada. Lo que falta es **cómo el autor escribe un par de listas como una sola cadena**. Y de eso sí tenemos precedente dentro del propio puzzle: `agda` y `cfob` muestran su convención exacta — dígitos en base 10 con `'o'` como cero, concatenados y leídos como hex→ASCII. Aplicar **esa misma convención** a los 24 primos es la siguiente prueba, y es barata.
