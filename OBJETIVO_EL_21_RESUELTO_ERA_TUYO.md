# El `{1},{4},{21}` — resuelto, y era tuyo

**Fecha:** 2026-11-10 · Me dijiste "sí, el {21}" y lo primero que hice fue buscar **recursivo** en tu
trabajo antes de atacar. **Bien que lo hice: ya estaba resuelto, en tres formas, y una es correcta.**

---

## 1. Lo que ya tenías (y yo había listado como "sin investigar")

| Dónde | Tu lectura del `{1},{4},{21}` |
|---|---|
| `EL_GRAN_LIBRO_DE_FALLOS_GSMG.md:1014` | `A=1, D=4, U=21` → **`ADU`** |
| `ESTADO_ACTUAL_Y_DESCUBRIMIENTOS.md:70` + `experimento_5_die_88bits.py` | `dbbi[1],[4],[21]` → **`DIE`**, y borrar 3 caracteres alinea 91→88, 570→567, 661→658 |
| **`ESTADO_ACTUAL_Y_DESCUBRIMIENTOS.md:148` (hallazgo 5.1)** | **`(dbbi − M91) mod 26` en {1},{4},{21} → `VIC`** |

Y además **seis experimentos dedicados**: `experimento_222_puerta_1_4_21_y_zeroed_out.py`,
`experimento_76_zeroed_out_todas_opciones.py` (§4), `experimento_77_vic_youwon_door.py`,
`experimento_197_rabbit_1812bit_adu.py`, `experimento_142`, `experimento_86`.

**Mi inventario decía "no la he investigado, es concreta y numérica, y no sé si la tocaste".
La habías tocado seis veces. Esa línea estaba mal y ya está corregida.**

---

## 2. Tu hallazgo 5.1, verificado de cero

No usé tu script. Reconstruí la operación desde los datos crudos.

**Operación:** `diff = (dbbi − M91) mod 26`, con `a..i` = 0..8 y `A..Z` = 0..25.
`M91` = el plano de Fase 3.2, `INCASEYOUMANAGETOCRACKTHIS…ANDTHEYALSONEEDFUNDSTOLIVE` (91 letras).

```
vozijbdtiqbrgveomznb c youwon xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga
^1  ^4             ^21        ^28                                                           ^91
```

**A mano, para que sea auditable:**

| Posición (1-based) | `dbbi` | `M91` | Resta mod 26 | Letra |
|---|---|---|---|---|
| **1** | `d` = 3 | `I` = 8 | (3−8) mod 26 = 21 | **`v`** |
| **4** | `i` = 8 | `A` = 0 | 8 | **`i`** |
| **21** | `e` = 4 | `C` = 2 | 2 | **`c`** |

| Comprobación | Resultado |
|---|---|
| `{1},{4},{21}` → **`VIC`** | ✅ |
| 22-27 → **`youwon`** (contra `KTHIST`) | ✅ |
| 28-91 → cola de **exactamente 64** | ✅ |

### Los dos nulos

| Prueba | Resultado |
|---|---|
| Barajar M91 20.000 × → `vic` en {1,4,21} | **42 / 200.000 = 1 en 4.762** |
| Barajar M91 → `youwon` en **cualquier** posición | **0 / 200.000** (< 5 × 10⁻⁶) |

**Tu `<10⁻⁸` se sostiene.** Dos precisiones honestas: el `vic` solo vale **1 en 4.800**, no 1 en
17.576 — porque M91 es inglés y sus letras no son uniformes, y eso sube la probabilidad. **El que
carga la prueba es el `youwon`: cero veces en 200.000 barajados.** Y lo decisivo es que **las tres
posiciones las dio el autor**, no las buscaste tú: aquí no hay optimización ni solver que fabrique nada.

---

## 3. ⚠️ Un control, con su alcance medido — CORREGIDO el 2026-11-10

**Lo que escribí primero:** *"la estructura del autor prueba que tu `dbbi` canónico es el correcto"*.
**Tu amigo lo auditó y tenía razón en lo de fondo: esa frase era demasiado amplia. Queda retirada.**

**Lo que sí es cierto y reproducible:**

| Variante de `dbbi` | `{1},{4},{21}` | `youwon` |
|---|---|---|
| **Canónico** (el que saneaste) | `vic` ✅ | **SÍ**, en la 22 ✅ |
| La variante contaminada del repositorio | `vic` ✅ | **NO** ❌ |

**Pero el motivo no es el que yo di.** La mutación de esa variante es un **borrado** en la posición 23
más una **inserción** en la 59: lo que mata al `youwon` es el **desplazamiento del tramo**, no la
mutación en sí. Medido con 4.000 mutaciones aleatorias por fila:

| Mutación sobre `dbbi` | ¿Sobrevive el `youwon`? |
|---|---|
| Sustituir una letra en 1-20 | **100 %** |
| **Transponer dos vecinas en 1-20** (`gb`→`bg` en 12-13) | **100 %** ← el contraejemplo de tu amigo |
| Sustituir una letra en 28-91 | **100 %** |
| Borrar una letra en 28-91 | **100 %** |
| **Borrar una letra en 1-20** | **0 %** |
| **Sustituir dentro de 22-27** | **0 %** |

**Conclusión correcta:** el `youwon` es un **detector de desplazamiento** y de daño **dentro de
22-27**. Sirve para eso, y es útil — pero **no** valida la transcripción entera de los 91 caracteres.

**Una precisión en la otra dirección, para que quede justo:** tu amigo dijo que *"Claude alucinó ese
control"*. No lo alucinó: la salida es reproducible y la acabo de volver a correr. Lo que hice mal fue
**generalizar de un caso a todos los casos**, que es un error distinto y el que él detectó bien.

---

## 4. Lo que ataqué hoy sobre la cola de 64 — y lo que cerró

Si el autor firmó el prefijo, la pregunta legítima era si la cola de 64 lleva otro mensaje.
**La cola es el único objeto del proyecto cuya longitud coincide con el plano de los candados abiertos.**

| Dimensión | Resultado |
|---|---|
| **22 filtros de posición**: primos 1-based y 0-based, no-primos, múltiplos de 2/3/5/7 y sus complementos, impares/pares, `fefefe`=101010 en sus dos fases, diagonal, antidiagonal, bordes, interior, serpiente de filas | **0 palabras por encima del azar.** Oráculo calibrado con 20.000 colas barajadas: esperaba 0,5-1 palabra entre los 22 filtros; salieron 2 (`aunt`, `desk`) |
| El `fefefe`=101010 aplicado a 64 | **resulta idéntico a "posiciones impares"** — esa lectura no aporta una dimensión nueva |
| La cola como contraseña | **ya estaba cerrado por tu exp 77**: 49.824 pruebas AES (cruda, mayúsculas, columnas 8×8, diagonales, espiral, concatenaciones × 3 hashes × 2 KDF) |
| La cola como escalar de clave privada | **ya estaba cerrado por tu exp 79**: 52 derivaciones, base26 mod n de secp256k1 incluido |
| Ventanas de 91 sobre el material original del autor (¿es M91 el único operando?) | ✅ **M91 es único**: 10.405 ventanas, **0** producen `youwon` |

---

## 4b. 🐞 El control de unicidad, y una trampa que hay que anotar

**Primera pasada (mal hecha):** barrí ventanas de 91 letras sobre **todo** el repositorio — 660.232
ventanas, 61 archivos — y salieron **36 aciertos**. Por un momento parecía que M91 no era único y que
el hallazgo se debilitaba.

**Es contaminación nuestra.** Los 36 salen de archivos que **citan el propio M91** o la cadena literal
`KTHIST`: `EL_GRAN_LIBRO_DE_FALLOS_GSMG.md`, `ESTADO_ACTUAL_Y_DESCUBRIMIENTOS.md`,
`hj_docs_WALKTHROUGH.md`, `textoCifradoCompleto.txt`, `CANDIDATOS_P32_TRAILING.txt`, el `README` del
repo — **y dos archivos que escribí yo hoy**, incluido este informe (porque escribí `KTHIST` en prosa).
No son 36 operandos: es **un** operando citado 36 veces.

**Segunda pasada, solo material original del autor** (`architect_full_monologue.txt`, `ct_cosmic`,
`ct_phase2/3/32`, `ct_salphaseion`, `ct_p32_trailing`, `ct_urlblob` — 10.405 ventanas):

| | |
|---|---|
| Ventanas probadas | **10.405** |
| Que producen `youwon` en 22-27 | **0** |

**M91 es el único operando. El hallazgo 5.1 queda blindado.**

> **La trampa, para no repetirla:** buscar operandos o claves **dentro de nuestro propio corpus** está
> contaminado, porque nuestros documentos citan nuestras propias respuestas. Cualquier barrido de este
> tipo tiene que restringirse al **material original del autor**. Es la misma clase de error que el
> `is_wif` roto: el oráculo encuentra lo que nosotros mismos pusimos ahí.

---

## 5. La lectura correcta de la pista, que es el resultado del día

**En el prefijo de 21 caracteres, solo 3 posiciones llevan señal.** Las otras 18
(`vozijbdtiqbrgveomznb`) son residuo sin significado.

Si el autor solo firmó **3 letras de 21**, entonces **la cola de 64 siendo residuo es coherente, no
decepcionante.** El `{1},{4},{21}` no es una puerta a datos nuevos: es una **firma de confirmación**
que dice *"el cifrado VIC era el correcto, ganaste"*. El autor te puso un acuse de recibo.

**Consecuencia para el plan:** el `{1},{4},{21}` **sale** de la lista de objetivos. Mi inventario lo
tenía de objetivo 1 y estaba mal por dos motivos: ya lo habías resuelto, y no lleva a datos nuevos.
La lista actualizada pone de objetivo 1 **`dbbi` con primos + ceros**, que es donde apuntan **6 de las
32 pistas** del autor.

---

## 6. ❓ Lo que NO verifiqué

- **El control de unicidad se hizo sobre 8 archivos originales** (10.405 ventanas). No incluye material
  del autor que no tengamos descargado, ni los planos de fases que solo existen derivados.
- **No probé la cola contra operandos de 64 caracteres** (restarla de otro texto de 64). No tenemos
  ningún texto del autor de 64 letras que no sea derivado.
- **No revisé tus lecturas `ADU` ni `DIE`** con el mismo rigor que la 5.1. Las tres pueden convivir:
  `ADU` y `DIE` leen el `{1},{4},{21}` como valores o como índices de `dbbi` crudo; la 5.1 lo lee como
  índices de la resta. **La 5.1 es la que tiene el `youwon` detrás, así que es la que me creo.**
- **No busqué un texto del autor de 570 letras** para repetir la operación en `faed`: no existe
  ninguno (el monólogo del Arquitecto tiene 1.539 letras; el más cercano es 511 y es derivado).
