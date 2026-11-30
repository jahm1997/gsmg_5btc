# Volver al principio — el método del autor, y el código de colores

**Fecha:** 2026-11-10 · Nace de tu instinto de *"hay que regresar al principio y ver cómo se
descubrió cada fase"*. **Tu instinto coincide con una pista literal del autor, y de aplicarlo salió
la idea más elegante de la sesión. No abre nada todavía.**

---

## 1. Tu instinto estaba en el poema, literal

El poema oficial de 2020, el que nombra `yellowblueprimes`, dice:

> *"Roses are White but often Red. Yellow has a number and so does Blue.*
> ***Go back to the first puzzle piece without further ado.***
> *It might have shown you only one door, beware that the rabbits nest may contain a whole lot more."*

**"Vuelve a la primera pieza del puzzle."** El autor lo dice con esas palabras. No era intuición
tuya: era la pista.

---

## 2. 🌟 El patrón del autor, al repasar cómo se resolvió cada fase

| Fase | Cómo se resolvió | De dónde salió la respuesta |
|---|---|---|
| **0** | el tablero → 192 bits → la URL | **de los datos** (la única vez) |
| **1** | 8 tarjetas → WARNING/LOGIC/CAN YOU/DIG IT → la canción | **una canción de 1990** |
| **2** | `causality` | **una cita de Matrix Reloaded** |
| **3** | 7 partes, con `SafenetLunaHSM11110` y un FEN | **un modelo de HSM + una posición de ajedrez** |
| **3.2** | `jacquefresco` + `giveitjustonesecond` + `heisenbergsuncertaintyprinciple` | **una persona, una frase, un principio de física** |
| **SalPhaseIon** | los 6 bloques → los nombres de los ingredientes | de los datos, pero solo los **nombres** |

**La ley del autor: salvo la Fase 0, NINGUNA respuesta salió de calcular sobre los datos.**
Todas salieron de **reconocer una referencia cultural externa**. Nosotros llevamos el día entero
haciendo justo lo contrario: barridos sobre los datos.

---

## 3. 🌟 Aplicándolo al poema: el código de colores de resistencias

*"Yellow has a **number** and so does Blue"*. **En electrónica cada color TIENE un número.** Es el
código de bandas de las resistencias, que cualquier ingeniero reconoce al instante:

| | | | |
|---|---|---|---|
| negro **0** | marrón **1** | **rojo 2** | naranja **3** |
| **amarillo 4** | verde **5** | **azul 6** | violeta **7** |
| gris **8** | **blanco 9** | | |

**Y el poema nombra exactamente cuatro colores:**

> *"Roses are **White**(9) but often **Red**(2). **Yellow**(4) has a number and so does **Blue**(6)."*

### Y el `primes` del nombre encaja encima

| Color | Código | El n-ésimo primo |
|---|---|---|
| **Yellow** | **4** | el **4.º** primo = **7** |
| **Blue** | **6** | el **6.º** primo = **13** |

**`yellowblueprimes` = 7 y 13.** Y:

```
7 × 13 = 91   <-- la longitud EXACTA de dbbi
```

Y el **13** que llevamos todo el día tropezando:

| | |
|---|---|
| `dbbi` | 91 = **7 · 13** |
| `abba1` y π(570) | 104 = 8 · **13** |
| suma de las posiciones amarillas | 143 = 11 · **13** |

**Es la lectura más coherente que hemos tenido del ingrediente que falta**, y es exactamente el tipo
de referencia externa con la que el autor construyó todas las demás fases.

---

## 4. ❌ Pero no abre nada

| Barrido | Descifrados | Aciertos |
|---|---|---|
| 34 candidatos de `yellowblueprimes` (713, 137, 91, 46, 64, 233, los productos, las cuentas 9×4 y 15×6) × 16 de `yinyang` | **8.720** | **0** |
| La lectura literal: las 24 celdas en orden de espiral escritas como 4 y 6 → `666646664466664664464464`, más row-major, las 196 con el código completo | **1.168** | **0** |

Padding-ok 38 contra 34 y 6 contra 5. **El control plantado aparece en los dos**, así que los ceros
son válidos.

---

## 5. Dónde queda

**La idea del código de colores no está refutada: está sin confirmar.** Que no abra los candados
puede significar tres cosas distintas, y no sé cuál:

1. Que `yellowblueprimes` no sea 7 y 13.
2. Que sea 7 y 13 pero **escrito de otra forma** que no probé.
3. Que sea correcto pero **`yinyang` siga mal**, y como van concatenados, basta con que uno falle
   para que nada abra. **Esto es lo más probable: llevo todo el día probando pares de incógnitas.**

**Y si 7 y 13 es correcto, puede no ser un valor sino una INSTRUCCIÓN:** *"coloca `dbbi` en una
rejilla de 7 × 13"*. Las dos rejillas quedan impresas en el log de la prueba; las leí por columnas
y no dicen nada evidente, pero **no las he barrido en serio**.

---

## 6. ❓ Lo que NO verifiqué

- **Que el código de resistencias sea el sistema correcto.** Hay otros donde los colores tienen
  número (bolas de billar: amarillo 2, azul 5; códigos de cables). **Solo probé el de resistencias.**
- **El 7 × 13 = 91 puede ser coincidencia.** Es un solo número y lo encontré después de buscar.
  No lo he medido contra un nulo.
- **No barrí la rejilla 7 × 13 de `dbbi`** (lecturas por columnas, diagonales, boustrofedón,
  espiral dentro de la rejilla).
- **No probé `white=9, red=2`** como ingrediente propio, solo como derivados (23 y 3).
