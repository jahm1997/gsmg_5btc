# `yinyang` con la lente nueva — y una capa del tablero que no teníamos

**Fecha:** 2026-11-10 · Atacado desde la pista del bit 8. **No encontré el valor, pero sí dos cosas
medibles que no estaban documentadas, y una de ellas explica un misterio que llevábamos todo el día
arrastrando.**

---

## 1. ✅ Las 4 celdas que sobran del recorrido son el 2×2 central, y las cuatro son BLANCAS

La espiral tiene **196 celdas** y el recorrido de la URL son **192 pasos**. Sobran **4**, y son las
últimas de la espiral — el centro:

| Paso | Celda 1-based | Color |
|---|---|---|
| 193 | (7, 7) | **BLANCA** |
| 194 | (8, 7) | **BLANCA** |
| 195 | (8, 8) | **BLANCA** |
| 196 | (7, 8) | **BLANCA** |

**Confirma tu "centro 2×2 = 0000" por una vía completamente independiente.** Son las cuatro celdas
que **no participan** en codificar la URL.

---

## 2. 🌟 LA CAPA DE SUBCELDA — el dibujo existe y está medido

Comparando la rejilla **70×70** contra la **14×14** (cada celda son 5×5 subceldas):

| | |
|---|---|
| Subceldas que **no** coinciden con su celda padre | **37 de 4.900** (0,76 %) |
| Qué son | **las 37 son `#000000` dentro de una celda `#FFFFFF`** |
| Dónde | filas 30-42, columnas 32-45 del 70×70 |
| Celdas 14×14 afectadas | **7**: (6,6) (6,7) (7,6) (7,7) (7,8) (7,9) (8,6) 0-based |

```
...#.#........
..#.#.#.......
..#.#.#.......
..#.#.#.......
.#....#.......
#......###....
#..#......#.##
#..#.......#.#
#..........###
.##.....##...#
..............
..#...........
..#...........
```

**Es el conejo.** Dibujado en negro puro sobre las celdas blancas centrales, a resolución de
subcelda. Hasta hoy lo teníamos como "el contorno del conejo" de forma vaga; **ahora son 37 bits en
posiciones exactas.**

### Y esto resuelve el misterio de las dos celdas que cambiaban de color

Las celdas **(6,7)** y **(7,6)** —las que se volvían negras o blancas según el margen de muestreo, y
que nos dieron el 86/85 contra 87/84— **están las dos en la lista de las 7 que el dibujo toca**.
No era un problema de muestreo: **es que el conejo las cruza**.

### El detalle que puede ser señal

**Las 4 celdas que el URL NO usa —el 2×2 central (6,6) (6,7) (7,6) (7,7)— están TODAS tocadas por el
dibujo.** El autor metió el dibujo justo donde no había datos de la URL. Y las subceldas negras son
**37, que es primo**.

---

## 3. ❌ Los candidatos de `yinyang`, probados y a cero

### La lente nueva: la dualidad del bit 8

Si el color de cada celda es el **octavo bit** del carácter, el yin-yang del tablero quizá no sea
86/86 sino **15 unos contra 9 ceros**.

| | |
|---|---|
| Los 24 bits en orden | `111101110011110110010010` |
| Unos / ceros | **15 / 9** |
| Como entero de 24 bits | **16.203.154** (hex `f73d92`) |

### Y los cruces del balance en la espiral verificada

*"Once you **hit** a ying yang"* leído como un momento del recorrido: los pasos donde el conteo de
negras iguala al de blancas son **solo 4, y todos al principio: [2, 4, 6, 9]**. Después de la 9 no
vuelven a igualarse. **No hay señal ahí.**

### El barrido

| | |
|---|---|
| Candidatos de `yinyang` | **36** — el 15/9, el bit-string y sus valores, el 2×2 central, los cruces, el 86/86 clásico, 42, 101010 |
| Candidatos de `yellowblueprimes` | **12** — incluidas las listas verificadas de hoy |
| Descifrados | **6.912** |
| Padding-ok | 25 contra 27 esperados |
| **Aciertos en los candados reales** | **0** |
| Control plantado | **aparece** — el arnés funciona |

---

## 4. Dónde queda esto

**No encontré el valor de `yinyang`.** Lo que sí hice fue:

1. **Cerrar** la lectura de los cruces del balance con el indexado correcto (solo 4, todos al inicio).
2. **Confirmar** tu 2×2 central = 0000 por vía independiente.
3. **Documentar** una capa del tablero que estaba sin medir: **37 subceldas negras**, en 7 celdas,
   que es el dibujo del conejo.
4. **Explicar** de una vez por qué las celdas (6,7) y (7,6) daban conteos distintos.

**Lo que esa capa abre:** el tablero tiene **dos niveles de información**, no uno. El 14×14 lleva los
192 bits de la URL; el 70×70 lleva **37 bits más** que el 14×14 descarta, concentrados justo donde la
URL no llega. **Esos 37 bits nunca se han usado para nada.**

---

## 5. ❓ Lo que NO verifiqué

- **Los 37 bits son el contorno de un dibujo**, así que lo más probable es que sean solo eso: un
  dibujo. **No he probado que codifiquen nada**, ni los he pasado por el arnés.
- **No probé el 15/9 como dos piezas separadas** en la receta, solo concatenado.
- **La lectura del duck-rabbit de Jastrow como el yin-yang** (una figura que es dos cosas = dualidad)
  encaja temáticamente, pero tu exp 72 ya barrió las palabras `duck`, `rabbit`, `eend`, `konijn` con
  3.552 pruebas y 0 aciertos.
- **No miré el dibujo a resolución completa** (1047×1047), solo a 70×70. Puede tener más detalle.
- **`0x5f3759df` sigue sin probar.**
