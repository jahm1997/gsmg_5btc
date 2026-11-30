# Exp 301 + 302 — Los ceros, cerrados exhaustivamente. Y el número que faltaba: **son ~10, no 3**

**Fecha:** 2026-11-11 · Scripts: `experimento_301_ceros_exhaustivo.py`,
`experimento_302_ceros_en_primos_exhaustivo.py`

**En una línea:** 73,5 millones de candidatos recorridos **enteros** (no muestreados), 0 aciertos.
Pero la medición que los acompaña vale más que el cero: **a `dbbi` no le faltan 3 ceros, le faltan
~10**, y eso pone el espacio real en **1,9 × 10¹³** — tres millones de veces más grande que todo
lo que hemos recorrido. **La fuerza bruta ciega está muerta; la regla es obligatoria.**

---

## 1. Tu observación, confirmada con el control

Tu contraste es correcto y lo verifiqué de cero:

| Bloque | Símbolos | ¿tiene `o`? | Decodifica a |
|---|---|---|---|
| `agda` | 63 | ✅ sí (3) | `lastwordsbeforearchichoice` ✅ |
| `cfob` | 29 | ✅ sí (7) | `thispassword` ✅ |
| `dbbi` | 91 | ❌ no | — |
| `faed` | 570 | ❌ no | — |

Método: `abcdefghio → 1234567890`, decimal → hex → ASCII. **Control pasa en los dos.**

### La frontera de bytes, con números

| Bloque | Símbolos | Bytes reales | Byte líder | ¿imprimible? | Ratio |
|---|---|---|---|---|---|
| `agda` | 63 | 26 | 108 (`l`) | ✅ | **100 %** |
| `cfob` | 29 | 12 | 116 (`t`) | ✅ | **100 %** |
| `dbbi` | 91 | 38 | 33 (`!`) | sí | 42 % |
| `faed` | 570 | 237 | 27 | ❌ | 33 % ← *el azar exacto* |

---

## 2. 🔴 EL NÚMERO QUE FALTABA — son ~10 ceros, no 3

Medí cuántos ceros llevan los bloques **que sí funcionan**:

```
agda    63 símbolos,  3 ceros =  4,8 %
cfob    29 símbolos,  7 ceros = 24,1 %
TOTAL   92 símbolos, 10 ceros = 10,9 %     <- lo esperado en un número grande: 10,0 %
```

**Los dígitos decimales de un número grande están equidistribuidos: ~10 % son ceros.** Los dos
bloques que descifran cumplen esa ley (10,9 %). `dbbi` tiene **0 %**.

Resolviendo `z = (91 + z)/10`:

| Bloque | Símbolos | Ceros que faltan | Dígitos totales | Texto resultante | **Espacio real** |
|---|---|---|---|---|---|
| `dbbi` | 91 | **~10** | 101 | ~41 bytes | **C(101,10) = 1,9 × 10¹³** |
| `faed` | 570 | **~63** | 633 | ~262 bytes | C(633,63) = 6,4 × 10⁸⁷ |

**Tu mapa dice "+3 ceros = 39,03 B, única entera de 0 a 12".** Ese criterio buscaba la frontera de
bytes; esta medición busca la densidad de ceros, y las dos no coinciden. **Con 3 ceros el número
sigue sin tener la proporción de ceros que tiene cualquier número real.** Por eso ninguna variante
de 3 ó 4 podía funcionar: están en el rango equivocado.

---

## 3. Lo que cerré, exhaustivo

### Exp 301 — cualquier posición, hasta 4 ceros

| Bloque | Modo | k | Candidatos | Mejor ratio | Aciertos |
|---|---|---|---|---|---|
| `dbbi` | reemplazo | 0..4 | 2.798.342 | 76,3 % | **0** |
| `dbbi` | inserción | 0..4 | 3.321.960 | 75,0 % | **0** |
| `faed` | reemplazo | 0..2 | 162.736 | 46,8 % | **0** |
| `faed` | inserción | 0..2 | 163.878 | 49,2 % | **0** |

### Exp 302 — la lectura LITERAL de la pista del autor

> *"**Prime numbers required**; **some** characters must be zeroed out"*

Leído literal: los ceros van en posiciones **primas**, y *"some"* dice que es un **subconjunto**
de ellas. Primos ≤ 91 = 24 → **2²⁴ subconjuntos**, y eso cabe entero:

| Indexado | Modo | Candidatos | Mejor ratio | Aciertos |
|---|---|---|---|---|
| 1-based | reemplazo | 16.777.216 | 81,6 % | **0** |
| 1-based | inserción | 16.777.216 | 76,2 % | **0** |
| 0-based | reemplazo | 16.777.216 | 78,9 % | **0** |
| 0-based | inserción | 16.777.216 | 75,0 % | **0** |

**TOTAL de los dos experimentos: 73.556.080 candidatos. 0 aciertos.**

Oráculo: todos los bytes imprimibles. Para 38 bytes, p = 0,371³⁸ ≈ 2 × 10⁻¹⁷ → **falsos positivos
esperados ~10⁻⁹**. Si algo hubiera pasado, sería real. El mejor de 73 millones llegó al 81,6 %.

**Esto no es una muestra: es un cierre.** La lectura literal de la pista del autor sobre `dbbi`,
por este camino de decodificación, está agotada.

---

## 4. Dónde queda la vía

Quedan exactamente dos salidas, y la medición del punto 2 dice cuál es más probable:

1. **La regla de colocación no es "posiciones primas".** Sigue viva, pero cualquier regla nueva
   tiene que producir **~10 ceros** en `dbbi`, no 3 ni 4. Ese es el filtro que ahorra trabajo:
   una regla que dé 3 ceros ya se puede descartar sin correrla.
2. **`dbbi` no es texto ASCII por este camino.** Encaja con lo que ya tienes medido por seis vías
   independientes (χ² 40,2, todos los z-scores en ruido). El byte líder de `faed` ni siquiera es
   imprimible, y su ratio es 33 % — el azar exacto.

**Lo que ya no hay que volver a hacer:** fuerza bruta ciega de ceros. 1,9 × 10¹³ no se recorre, y
los dos trozos alcanzables ya están recorridos enteros.

---

## 5. ✅ Verificado de paso: `p32_trailing` sí es candado del autor

Descifré `ct_phase32.txt` y comprobé que el blob de `ct_p32_trailing.txt` está **literalmente
dentro** de su texto plano, justo después de *"Raising the stakes… on a sad board but as wide as
the first one seen"*. **A diferencia de `ct_urlblob`, este sí es pieza del autor.** Tu memoria era
correcta: la fase 3.2 está abierta y el `p32_trailing` es el candado incrustado en su cola.

(Miré si la frase de al lado era una pista sin explotar: **no lo es**, la tienes trabajada en los
Exps 11, 13, 78, 82, 115-121, 218 y 228. Idea retirada antes de proponerla.)

---

## 6. ❓ Lo que NO verifiqué

- **El cierre vale para este camino de decodificación** (decimal → hex → ASCII, el de agda/cfob).
  Si `dbbi` se lee en otra base o con otro método, nada de esto aplica.
- **El oráculo exige 100 % imprimible.** Si el plano de `dbbi` fuera binario (una clave cruda, una
  máscara), este barrido no lo vería. Registré el mejor ratio de cada tramo para que se note, pero
  no busqué estructura binaria.
- **`faed` solo está cerrado hasta k=2.** Su espacio real (~63 ceros) es inalcanzable por
  definición.
- **El cálculo de "~10 ceros" asume que `dbbi` codifica un número grande cualquiera.** Es una ley
  estadística, no una certeza: un número podría tener menos ceros por casualidad. Con 91 dígitos,
  tener exactamente 0 ceros por azar tiene probabilidad 0,9⁹¹ ≈ 0,0075 — poco, pero no imposible.
