# Exp 303 — `dbbi` con la regla de los 10 ceros: **754 billones de candidatos, cerrado**

**Fecha:** 2026-11-11 · Script: `experimento_303_dfs_ceros_completo.py`

**En una línea:** no hizo falta recorrer el espacio. Construyendo el número **de izquierda a
derecha**, cada dígito decidido fija ~0,42 bytes del resultado, así que ramas enteras de billones
de combinaciones mueren de un golpe. **7,54 × 10¹⁷ candidatos cubiertos con solo 1,69 millones de
nodos visitados. 0 aciertos.**

---

## 1. Por qué ahora sí se puede

El Exp 302 dejó la vía en un sitio incómodo: sabíamos que faltaban ~10 ceros y que
`C(101,10) = 1,9 × 10¹³` no se recorre.

**La salida fue no recorrerlo.** La dirección importa:

| Dirección | Bytes que fija cada dígito decimal | Nodos del árbol |
|---|---|---|
| Derecha → izquierda | `d/8` = **0,125** | 6,6 × 10⁹ — inviable |
| **Izquierda → derecha** | `log2(10)/8` = **0,415** | **1,7 × 10⁶** — segundos |

Con el prefijo `P` de `d` dígitos puestos, el número final está encerrado en

```
N ∈ [ P·10^(L−d) , (P+1)·10^(L−d) )
```

**Todo byte que valga lo mismo en los dos extremos de ese intervalo ya está decidido**, aunque
falten 80 dígitos por poner. Se comprueba, y si no es ASCII imprimible se corta la rama entera.

---

## 2. Control positivo: que reencuentre los ceros que ya conocemos

A `agda` y `cfob` les quité sus ceros y le pedí a la búsqueda que los volviera a poner:

| Bloque | Dígitos sin cero | z | Soluciones | ¿Reencuentra el original? |
|---|---|---|---|---|
| `agda` | 60 | 3 | **1 sola** | ✅ `lastwordsbeforearchichoice` |
| `cfob` | 22 | 7 | 81 | ✅ `thispassword` entre ellas |

**El método recupera la colocación verdadera.** En `agda` la solución es **única** — lo que dice
que, cuando el bloque es texto de verdad, esta búsqueda lo encuentra y además no deja ambigüedad.

---

## 3. Un bug mío, atrapado antes de reportar

Primera versión: asumí que todos los números de L dígitos tienen el mismo número de bytes. **Es
falso en 7 de las 16 longitudes** (L = 92, 94, 97, 99, 102, 104, 106). Ahí la extracción de bytes
se desalinea y **se pierden soluciones**. Corregido partiendo el rango en tramos de longitud de
byte constante. Los conteos de abajo son los de la versión corregida.

---

## 4. El resultado

| z | L | Espacio `C(L,z)` | Nodos visitados | Aciertos |
|---|---|---|---|---|
| 0 | 91 | 1 | 8 | 0 |
| 5 | 96 | 61.124.064 | 759 | 0 |
| **10** | **101** | **19.212.541.264.840** | **13.520** | **0** |
| 13 | 104 | 12.233.149.001.721.760 | 2 | 0 |
| 15 | 106 | 648.356.897.091.253.280 | 1.674.676 | 0 |
| | | **TOTAL 754.067.260.747.435.880** | **1.689.109** | **0** |

**754 mil billones de candidatos. Cero.**

### Lo que dice el byte líder — y por qué el árbol es tan barato

El trabajo lo hace casi entero la primera cifra. `dbbi` empieza por `42…`, y eso fija la magnitud:

| L | ¿Puede el primer carácter ser imprimible? |
|---|---|
| 93, 95, 100, 102, 105 | ❌ **imposible de entrada** (5 longitudes) |
| 91, 92, 94, 96, 97, 98, 99, **101**, 103, 104, 106 | ✅ posible (11 longitudes) |

> **Corregido el 2026-11-11.** La primera versión decía *"solo L = 91, 96, 98, 101 y 103"*. **Era un
> error mío**: esa lista salía de mirar solo las longitudes con número de bytes constante y omitía
> las 6 que parten en dos tramos (92, 94, 97, 99, 104, 106), que también admiten byte líder
> imprimible. **El resultado no cambia** — la búsqueda sí trataba los tramos partidos bien (es el
> bug que corregí en §3); lo que estaba mal era la explicación de por qué el árbol sale barato.

**`z = 10` → `L = 101` es una de las pocas longitudes donde el plano *puede* empezar por un
carácter imprimible.** O sea: tu regla de los 10 apuntó a una región viva, la búsqueda la recorrió
**entera**, y está vacía. Eso es lo que convierte el cero en información.

---

## 5. Dónde queda `dbbi`

Sumando los tres experimentos de hoy:

| | Candidatos | Aciertos |
|---|---|---|
| Exp 301 — cualquier posición, k ≤ 4 | 6.446.916 | 0 |
| Exp 302 — los 2²⁴ subconjuntos de posiciones primas | 67.108.864 | 0 |
| **Exp 303 — TODO z de 0 a 15, completo** | **754.067.260.747.435.880** | **0** |

**La hipótesis "`dbbi` es texto ASCII con ceros insertados" está cerrada.** No para una regla de
colocación concreta: **para todas a la vez**, hasta 15 ceros. Ya no hay que buscar la regla —
no existe regla que funcione dentro de ese rango.

Queda una sola salida viva: **`dbbi` no es texto por este camino.** Lo que encaja con todo lo que
ya tenías medido (χ² 40,2, seis z-scores en ruido, el byte líder de `faed` ni siquiera imprimible).

---

## 6. ❓ Lo que NO verifiqué

- **El oráculo exige que cada byte sea imprimible.** Si el plano de `dbbi` es **binario** (una
  clave cruda, una máscara, un flujo), esta búsqueda no lo ve **y no puede verlo**: la poda por
  intervalos necesita un criterio byte a byte, y "cualquier byte vale" no poda nada. **Ese es el
  límite real de este resultado.**
- **Está corriendo una versión con tolerancia** (permitir 1 byte no imprimible). Al cierre de este
  documento **no ha terminado** — el árbol crece mucho al dar ese margen. No tengo su resultado.
- **Vale para el camino decimal → hex → ASCII**, el de `agda`/`cfob`. Otra base, otro método, otra
  historia.
- **z ≤ 15.** Si faltaran 20 ceros, no está cubierto. La medición de densidad dice ~10, y 15 da
  margen, pero no es una demostración.
- **`faed` no está tocado aquí.** Su z es ~63 y el espacio 6,4 × 10⁸⁷; la poda ayudaría, pero no
  lo he corrido.
