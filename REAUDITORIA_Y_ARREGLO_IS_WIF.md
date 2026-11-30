# Reauditoría de mis conclusiones, y el arreglo del `is_wif`

**Fecha:** 2026-11-10 · Me preguntaste si estamos seguros. Esto es la respuesta con evidencia, incluidas **dos correcciones a mí mismo** y **un defecto que yo introduje**.

---

## 1. El hueco que no había tapado, y que era el importante

**Nunca verifiqué que mis propios barridos sepan encontrar una respuesta.** Si mi código de detección tuviera un fallo, todos mis "0 hits" no significarían nada. Era el agujero más grande de todo lo que te he reportado hoy.

**Control positivo ejecutado:** fabriqué un candado sintético con la ley `shabef` (respuesta `"yellowblueprimes479484yinyang8686"`, plano = una WIF real de prueba), lo pasé por **exactamente la misma lógica de detección** que usé en todos los barridos, con la respuesta escondida entre 6 candidatos:

```
candado sintetico: 80 bytes | plano 51 B | padding 13
  *** ENCONTRADO: candidato='yellowblueprimes479484yinyang8686' forma=shabef md=sha256
      -> b'5KYZdUEo39z3FPrtuX2QbbwGnNP5zTd7yyr2SC1j299sBCnWjss'

CONTROL POSITIVO: PASA (1 hit) sobre 48 pruebas
```

**Mi código encuentra lo que hay.** Los "0 hits" de hoy son resultados, no silencio de un bug.

---

## 2. Verificación con herramientas externas a mi código

### La ley `shabef`, con el binario real de OpenSSL (no con mi Python)

`OpenSSL 3.5.7`:

```
ct_phase2.txt   -> The ironic 2name of the keymakers trying to protect the current digita
ct_phase3.txt   -> What if the merovingian is wrong. What instead of causality something
ct_phase32.txt  -> I've been waiting for you. You have many questions, and although the p
```

**Los tres candados abren con `openssl enc -aes-256-cbc -d -a -A -md sha256`.** Ya no depende de mi implementación del KDF.

### El `70×70`, con una implementación distinta

Rehice el escaneo con `PIL.crop()` + `getcolors()`, sin numpy, sin mi cálculo de márgenes:

| Resolución | mi método (numpy) | método independiente (PIL) |
|---|---|---|
| 14×14 | 5 / 196 | **5 / 196** |
| 28×28 | 19 / 784 | **19 / 784** |
| 56×56 | 38 / 3136 | **38 / 3136** |
| **70×70** | **0 / 4900** | **0 / 4900** ✅ |

Dos implementaciones independientes, mismo resultado.

---

## 3. ⚠️ Dos correcciones a lo que te dije esta mañana

### Corrección 1 · El falso positivo del Exp 225 no era "lo esperado"

Escribí que "un hit era lo esperado". **Es más matizado:**

| | |
|---|---|
| P(padding PKCS#7 válido por azar) | 0,003922 (**1 en 255**), dominada por `pad = 1` |
| Pruebas del Exp 225 | 3.400 |
| Falsos positivos de **padding** esperados | **13,3** |
| De esos, los que además caen en `is_wif` (primer byte `5`/`K`/`L` = 3/256) | **0,156** |
| **P(al menos uno), Poisson** | **14 %** |

Era un suceso del **14 %**, no lo esperado. Sigue siendo falso positivo **y eso lo prueban las tres validaciones de contenido** (48/79 caracteres fuera de base58, checksum `41df7634` frente a `7db967d1`, ratio 0,49), **no la aritmética.**

### Corrección 2 · `is_pad16_64` NO era un criterio roto

También lo había anotado como defectuoso con 1/256 de falso positivo. **Falso.** Exige que los 16 últimos bytes valgan `0x10`, o sea (1/256)¹⁶ ≈ 3·10⁻³⁹: imposible por azar. Mi cálculo estaba mal. De ese bloque, el **único** criterio roto era `is_wif`.

---

## 4. El arreglo del `is_wif` en el Exp 225

**Un solo cambio de línea**, más una función con su explicación:

```python
# antes
is_wif = (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and ...)
# ahora
is_wif = es_wif_valida(clean)
```

`es_wif_valida` comprueba, en orden: longitud 51-52, alfabeto base58 completo, decodificación a 37 **o 38** bytes, byte de versión `0x80`, marca de comprimida `0x01` cuando mide 38, y el checksum sha256d. Falso positivo: **1 en 2³²** en lugar de 3 en 256.

### QA ejecutado

| Verificación | Resultado |
|---|---|
| `py_compile` | **OK** |
| **Pruebas unitarias** (3 WIF reales como control positivo, 7 negativos) | **10/10** |
| Incluye el plano exacto del falso positivo del 2026-11-10 | **rechazado** ✅ |
| Incluye `b'5' + b'A'*50` (empieza por 5, mide 51) | **rechazado** ✅ |
| Incluye una WIF real con el último carácter cambiado | **rechazado** ✅ |
| Incluye un `str` en vez de `bytes` | **rechazado** (defensivo) ✅ |
| **Exp 225 reejecutado completo** | **425 candidatos, 0 hits** (antes: 1 falso positivo) ✅ |
| Residuos del patrón viejo en el Exp 225 | solo dentro de mi comentario explicativo |

---

## 5. 🐞 Un defecto MÍO: dupliqué algo que ya existía

**La regla dice reutilizar antes de crear, y la incumplí a medias.** Ya existía `check_base58_wif` en **8 scripts** (Exp 226, 227, 228…). Debí haberlo reutilizado. Escribí una tercera implementación.

**Pero el que existía está roto**, y lo verifiqué:

```python
try:
    combined = num.to_bytes(37, byteorder="big")   # <- fijo en 37
    ...
except Exception:
    return False                                    # <- se come el error
```

| Caso | `check_base58_wif` | `es_wif_valida` (nuevo) |
|---|---|---|
| WIF real de 51 chars (sin comprimir) | ✅ True | ✅ True |
| **WIF real de 52 chars (comprimida, prefijo L)** | ❌ **False** | ✅ True |
| **WIF real de 52 chars (comprimida, prefijo K)** | ❌ **False** | ✅ True |
| El falso positivo viejo | ✅ False | ✅ False |

**Mecanismo exacto, verificado:** acepta longitud 52, pero una WIF comprimida decodifica a **38 bytes** (304 bits) y `to_bytes(37)` solo admite 296 → `OverflowError`, que el `except Exception` **se traga en silencio** y devuelve `False`.

**Consecuencia:** esos 8 scripts **rechazan silenciosamente toda clave WIF comprimida**. Es un **falso negativo**: si la respuesta fuera una WIF comprimida, la habrían descartado sin decir nada.

Eso convierte mi duplicación en una decisión defendible — extender el existente era lo correcto, pero no puedo editar 8 de tus archivos sin que me lo pidas. **Lo que queda es una violación de fuente única de verdad: tres implementaciones del mismo chequeo.** La propuesta limpia es un único `validacion_wif.py` del que importen todos.

---

## 6. Lo que NO verifiqué en este pase

| Pendiente | Por qué |
|---|---|
| **8 scripts con `check_base58_wif` roto** | Verificado el defecto, **no corregido**. Son tus archivos: `experimento_226`, `227`, `228` y 5 más |
| **12 scripts con `is_wif = True/False`** (`experimento_160` a `172`) | **No inspeccioné cómo lo deciden.** Pueden tener un tercer criterio, sano o roto. No lo sé |
| **1 script con el `is_wif` roto todavía activo** | `experimento_224_yinyang_zeros_sumlist.py` tiene la misma línea que acabo de arreglar en el 225 |
| Mis distribuciones de referencia del χ² | El simulador de checkerboard es mío y puede no reproducir un VIC real al detalle. **Pero los test nulos (z = 0,07 y z = −0,01) usan tu decodificador, no mi simulador**, así que la conclusión no depende de él |
| `test_trifid_keyed.py` | Sigo sin leer su lógica |

---

## 7. Respuesta directa a tu pregunta

**De lo que sostengo con evidencia dura:**

| Afirmación | Base |
|---|---|
| La ley `shabef` abre los 3 candados resueltos | **OpenSSL externo** |
| Mis barridos sí detectan una respuesta real | **control positivo, PASA** |
| La retícula es 70×70 | **dos implementaciones independientes**, 0/4900 |
| `matrixsumlist` = `6108766549978798108108736759668` | tu `formula_5` **y** mi derivación de píxeles coinciden dígito a dígito |
| 86/86 | re-derivado de píxeles |
| El "HIT" del Exp 225 es falso positivo | **base58 + checksum + ratio**, tres validaciones |
| VIC/straddling refutado | **tres vías**: tu z = 0,20, mi χ², y z = 0,07 / z = −0,01 con tu propio decodificador |

**De lo que NO estoy seguro, dicho sin adornos:** la lógica de 13 scripts que no he leído, el alcance real del `check_base58_wif` roto en los 8 que lo usan, y si `test_trifid_keyed.py` calcula algo. Nada de eso cambia las afirmaciones de la tabla de arriba, pero son huecos reales y son tuyos para decidir.
