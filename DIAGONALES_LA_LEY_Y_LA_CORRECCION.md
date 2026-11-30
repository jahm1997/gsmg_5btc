# Las diagonales — la ley legible, y una corrección de mi propio número

**Fecha:** 2026-11-10 · Atacado como pediste. **No abre nada, pero salió una forma de ver la ley
que un humano sí puede ver, y tuve que corregir a la baja un número que te di hace una hora.**

---

## 1. 🌟 LA LEY, en forma legible: `(r − c) ≡ 3 (mod 4)`

Las 24 celdas de color ocupan solo **7 de las 27 diagonales**, y son exactamente estas:

```
r − c  =  −13, −9, −5, −1, +3, +7, +11
```

**Es una progresión aritmética de paso 4.** Y sus valores absolutos son **{1, 3, 5, 7, 9, 11, 13}**:
los siete números impares, cada uno una sola vez.

| | |
|---|---|
| **Las 24 cumplen `(r − c) mod 4 == 3`** | **24 de 24** |
| Casillas del tablero que lo cumplen | **49 de 196** (y 49 = 7²) |
| Consecuencia | **las 24 están en una sola mitad del damero** (todas con `r+c` impar) |

### Por qué importa aunque NO sea un hallazgo nuevo

**Lo comprobé antes de venderlo: esta ley y la de los múltiplos de 8 son EL MISMO HECHO.** Estar en
un múltiplo de 8 de la espiral **ya fuerza** `(r−c) ≡ 3 (mod 4)` — es geometría de la espiral, no
dos cosas distintas. De hecho la ley del mod 4 es **más débil** (1 entre 6×10¹⁶ contra 1 entre
3,8×10³⁰).

**Pero vale como herramienta:** es la forma en que **un humano con el tablero delante** puede ver la
estructura sin calcular ninguna espiral. Solo hay que restar fila menos columna. Y explica de un
plumazo la "diagonal del conejo" que viste: **todas las celdas de color están obligadas a vivir en
esas 7 diagonales**, así que las rachas aparecen solas.

---

## 2. ⚠️ CORRECCIÓN — mi "1 entre 50.000" estaba inflado 1.400 veces

Hace una hora te dije que las dos rachas diagonales de 5 y 6 celdas eran **1 entre 50.000**. **Ese
número estaba mal**, y el error es mío y de método.

**Lo que hice mal:** calculé el nulo repartiendo 24 celdas **por todo el tablero**. Pero ya sabíamos
que las 24 están obligadas a caer en las 49 casillas de la ley. **El nulo tiene que condicionarse a
lo que ya sabes**, no ignorarlo.

| Nulo | P(dos o más rachas ≥5) |
|---|---|
| Sin condicionar (el que te di) | 0,002 % → 1 entre 50.000 |
| **Condicionado a la ley** (24 dentro de las 49) | **2,8 %** |

**Las rachas siguen siendo algo notables (2,8 %), pero no son extraordinarias.** Son en buena parte
**una consecuencia de la ley**, no una señal aparte. Retiro el 1 entre 50.000.

> **La lección, que vale más que el número:** un nulo que ignora la estructura ya conocida
> **sobreestima**. Siempre hay que condicionar a lo que ya está establecido.

---

## 3. ❌ Las diagonales como `yellowblueprimes` — a cero

Los datos que entregan:

| | Celdas | Bits | Valor | Caracteres de la URL |
|---|---|---|---|---|
| **D1** | (5,10)→(9,14) | `00001` | **1** | 22,19,15,10,4 → `tldhg` |
| **D2** | (9,6)→(14,11) | `100101` | **37** | 23,21,18,14,9,3 → `enpetm` |

23 candidatos (los bits, los valores, las posiciones, las letras y sus órdenes) × 11 ranuras ×
2 formas × 4 candados × 2 KDF = **4.064 descifrados**. Padding-ok 15 contra 16 esperados.
**0 aciertos.** El control plantado aparece, así que el cero es válido.

---

## 4. ❌ Y el 37: coincidencia, medida

Los bits de D2 dan **37**, y el dibujo del conejo tenía **37** subceldas negras.

| | |
|---|---|
| D2 son **6 bits** | 64 valores posibles |
| P(dar exactamente 37) | **1/64 = 1,56 %** |
| Y lo comparé contra un número que yo ya conocía | **post-hoc** |

**1 entre 64 no es evidencia de nada.** Cerrado.

---

## 5. Lo que queda en pie

1. **La ley `(r−c) ≡ 3 (mod 4)`** como herramienta de lectura humana del tablero. No es un hecho
   nuevo, pero es el **único** que se puede verificar a ojo con el tablero delante.
2. **El reparto por diagonal**, que sí es información y no lo habíamos mirado:

| r−c | celdas | de las posibles | azules / amarillas |
|---|---|---|---|
| −13 | 1 | 1 | 0 / 1 |
| −9 | 1 | 5 | 1 / 0 |
| **−5** | **7** | 9 | 3 / 4 |
| −1 | 3 | 13 | 2 / 1 |
| **+3** | **8** | 11 | 5 / 3 |
| +7 | 2 | 7 | 2 / 0 |
| +11 | 2 | 3 | 2 / 0 |

**Las dos diagonales centrales (−5 y +3) se llevan 15 de las 24.** Y la ocupación no es uniforme:
+11 tiene 2 de 3 posibles (67 %) mientras −1 tiene 3 de 13 (23 %).

---

## 6. ❓ Lo que NO verifiqué

- **No probé el reparto por diagonal como valor** (la lista 1,1,7,3,8,2,2 o las fracciones).
- **El nulo condicionado usa 24 de 49 uniformes**; la distribución real podría tener más estructura
  que eso, lo que haría las rachas aún menos sorprendentes.
- **No he mirado si el reparto 1,1,7,3,8,2,2 coincide con algo** del resto del puzzle.
