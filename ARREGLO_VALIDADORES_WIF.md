# Arreglo de los validadores WIF — y dos correcciones a mi informe anterior

**Fecha:** 2026-11-10 · Autorizado por ti ("sí, arregla los 8").

---

## 0. Dos correcciones antes que nada

### Corrección 1 · No eran 8 archivos, eran 4

Te dije que `check_base58_wif` estaba en **8 scripts**. **Falso.** Mi `grep` contaba **ocurrencias**, no archivos: son **4 archivos con 3 ocurrencias cada uno** (la definición más dos llamadas).

Los 4 reales: `experimento_226_aritmetica_91digitos_y_first_hints.py`, `experimento_227_shabef_beaufort_y_factores_primos.py`, `experimento_228_sadboard_28_triangulo_91_y_faed95.py`, `experimento_229_descifrado_dbbi_faed_y_llaves_cruzadas.py`.

### Corrección 2 · Los 12 scripts que me preocupaban NO estaban rotos

Dije que no había inspeccionado los 12 (`experimento_160` a `172`) y que podían tener un criterio roto. **Los revisé y están sanos.** Su variante es:

```python
is_wif = False
if pt and pt[0:1] in (b"5", b"K", b"L") and len(pt) >= 51:
    if all(c in B58_CHARS for c in pt[:51]):
        is_wif = True
```

**Sí comprueba el alfabeto base58 de los 51 caracteres.** No tiene checksum, pero eso basta de sobra.

### Las tres variantes del repo, con su tasa de falso positivo medida

| Variante | Dónde | Comprueba | Falso positivo |
|---|---|---|---|
| **A — rota** | Exp **224** y **225** | solo primer byte `5`/`K`/`L` + longitud ≥ 51 | **3/256** → 1 cada **85** descifrados con padding válido |
| **B — sana** | Exp 160 a 172 (12 scripts) | + alfabeto base58 de 51 chars | 1,5·10⁻³⁵ |
| **C — sana** | Exp 226 a 229 (4 scripts) | + base58 completo **+ checksum** | ~1/2³² |

**El único patrón roto era el A, en 2 scripts.** Los otros 16 estaban bien. Mi alarma era desproporcionada y te la corrijo.

---

## 1. Lo que estaba mal en los 4 de `check_base58_wif`

No era un falso positivo: era un **falso negativo**, que es peor para lo que buscamos.

```python
combined = num.to_bytes(37, byteorder="big")   # <- ancho fijo en 37
```

La función acepta longitudes **51 y 52**, pero una WIF **comprimida** (52 caracteres base58) decodifica a **38 bytes**: `0x80` + 32 de clave + `0x01` de marca + 4 de checksum = 38. Con `to_bytes(37)` no cabe → `OverflowError`.

**Y las dos variantes fallaban de forma distinta**, verificado:

| Archivo | Con una WIF comprimida real |
|---|---|
| `experimento_226` (sin `try/except`) | **lanza `OverflowError`** — rompe el script |
| `experimento_227`, `228`, `229` (con `except Exception: return False`) | **devuelve `False` en silencio** |

El `except Exception` desnudo es el antipatrón de *catch silencioso*: se tragaba el error y el script seguía como si la clave no fuera válida.

**Consecuencia:** esos 4 scripts **rechazaban toda clave WIF comprimida**. Si la respuesta del puzzle fuera una WIF comprimida (las que empiezan por `K` o `L`), la habrían descartado sin decir una palabra.

---

## 2. El arreglo

Quirúrgico, **una línea sustituida por dos** más el comentario del por qué, en cada uno de los 4. El resto de la función intacto:

```python
# antes
combined = num.to_bytes(37, byteorder="big")

# ahora
ancho = 38 if len(data) == 52 else 37
combined = num.to_bytes(ancho, byteorder="big")
```

**Comportamiento para las WIF de 51 caracteres: idéntico.** Solo se añade el caso que faltaba.

Y en **`experimento_224`** apliqué el mismo arreglo que ya habías autorizado para el 225 (regla de cambios completos: el mismo defecto en sus dos usos), con la función `es_wif_valida` y su explicación.

---

## 3. QA ejecutado

| Fase | Verificación | Resultado |
|---|---|---|
| **Previa** | *Dry-run*: la línea a cambiar aparece **exactamente una vez** por archivo, con su indentación (4 espacios en el 226, 8 en los otros tres) | **OK, 4/4** |
| **F4.1** | `py_compile` de los 5 archivos tocados | **OK** |
| **F4.3** | Relectura del bloque resultante en ambas variantes | **OK** |
| **F4.4** | **Pruebas unitarias desde cada archivo**: 8 casos × 4 archivos | **32/32** |
| | — 3 WIF reales (51 sin comprimir, 52 con prefijo `L`, 52 con prefijo `K`) | aceptadas ✅ |
| | — 2 WIF reales con el último carácter alterado | rechazadas ✅ |
| | — el falso positivo viejo `b'5' + b'A'*50` | rechazado ✅ |
| | — cadena fuera de base58, y cadena demasiado corta | rechazadas ✅ |
| **F4.4** | `experimento_224` con `es_wif_valida` | **6/6** |
| **F4.6** | **Regresión: los 4 reejecutados completos** | ver abajo |
| **F4.2** | Búsqueda de residuos del patrón roto en todo el repo | **ninguno** |
| **F4.2** | Búsqueda de `to_bytes(37, byteorder` en todo el repo | **ninguno** |

### Regresión

| Script | Totales tras el arreglo | Antes del arreglo |
|---|---|---|
| `experimento_227` | 5.173 probados, 0 hits | **5.173, 0** — idéntico ✅ |
| `experimento_228` | 151 probados, 0 hits | **151, 0** — idéntico ✅ |
| `experimento_229` | 1.014 probados, 0 hits | **1.014, 0** — idéntico ✅ |
| `experimento_226` | 663 probados, 0 hits | **no tengo medida previa** ⚠️ |
| `experimento_224` | corre y completa | no tengo medida previa ⚠️ |

**Ningún total cambió** en los tres que sí tenía medidos. El arreglo no altera resultados: solo abre un caso que antes se descartaba.

---

## 4. 🐞 Deuda que queda, y es mía

**Hay tres implementaciones del mismo chequeo en el repo**, y una de ellas la añadí yo:

| Implementación | Dónde | Estrictez |
|---|---|---|
| `es_wif_valida` | Exp **224** y **225** (mía) | base58 + ancho + **`0x80`** + **marca `0x01`** + checksum |
| `check_base58_wif` | Exp **226** a **229** (tuya, arreglada) | base58 + ancho + checksum — **sin** `0x80` ni marca |
| el bloque en línea | Exp 160 a 172 (tuya) | base58 de 51 chars, **sin** checksum |

**Esto viola fuente única de verdad** y la regla de tres. No lo consolidé porque consolidar significa crear un módulo e importarlo desde 18 scripts, y tus scripts se lanzan desde la raíz del repo con rutas relativas: una importación mal puesta los rompe todos. **Es un cambio estructural y no lo hago sin que me lo pidas.**

**La propuesta, si quieres:** un `validacion_wif.py` en `puzzles/gsmg_5btc/` con la versión estricta, y los 18 scripts importándolo. Ventaja: un solo sitio que arreglar la próxima vez. Riesgo: tocar 18 archivos y sus rutas de importación.

Diferencia práctica entre la mía y la tuya arreglada: la tuya aceptaría como "WIF" una dirección Bitcoin con checksum válido de 51-52 caracteres. Con un falso positivo de 1 en 2³², da igual para este barrido.

---

## 5. Lo que NO verifiqué

| Pendiente | Por qué |
|---|---|
| **`experimento_226` y `224`: totales previos** | No los había medido antes de tocar, así que **no puedo comparar su regresión**. Corren, compilan y sus pruebas unitarias pasan, pero no sé si su conteo era otro |
| **Si alguno de los 4 habría encontrado algo** con WIF comprimida | Los reejecuté y dan 0 hits, así que **no**: el arreglo no destapó ninguna respuesta oculta |
| `test_trifid_keyed.py` | Sigo sin leer su lógica |
| Los otros ~800 scripts | Audité este patrón concreto en todos. No he leído la lógica de cada uno |

**Archivos que toqué en este pase:** `experimento_224`, `226`, `227`, `228`, `229`. **Cero `git`.**
