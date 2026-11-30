# Impacto real del saneamiento de `dbbi` — y el "HIT" del Exp 225, auditado

**Fecha:** 2026-11-10 · Después de que tú corrieras `sanitizar_todos_los_scripts_dbbi.py` a las 12:49:56.
**Esto es lo que quedaba sin verificar en el inventario: si alguna conclusión cambia con el dato bueno.**

---

## 1. Primero lo urgente: el Exp 225 reporta un HIT. Es FALSO POSITIVO

Al reejecutar `experimento_225_abba_mask_y_linux_pipes.py` con el `dbbi` correcto, el script imprime:

```
🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN salph (sha256)!!! 🎉🎉🎉
Desc: sha_upper: the flower blos
Key (64B): b'FA284E9E71BF4EFBCBF9E9D445EDD8D5F705768B07A3633D95A2E06717BE'
Plaintext (79B, ratio=0.49)
```

**No rompimos nada. Es un artefacto del oráculo del script.** Tres validaciones independientes:

### V1 · La causa exacta, en el código

`experimento_225_abba_mask_y_linux_pipes.py`, línea 44:

```python
is_wif = (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and ...)
```

El plano descifrado empieza por el byte **`0x35`**, que es el carácter ASCII **`'5'`**, y mide 79 bytes ≥ 51. **Con eso el script lo declara WIF.** No comprueba el alfabeto base58, ni el checksum, ni el byte de versión `0x80`. Un byte cualquiera es `'5'` con probabilidad 1/256.

### V2 · El plano no es base58, ni de lejos

**48 de sus 79 caracteres están fuera del alfabeto base58** (`\xac`, `\xc8`, `\xf0`, `\x8b`…). Y su ratio de imprimibles es **0,49** — ruido binario. Los tres candados realmente resueltos dan frases en inglés legibles (*"The ironic 2name of the keymakers…"*, *"What if the merovingian is wrong…"*, *"I've been waiting for you…"*).

### V3 · El checksum base58check falla

```
checksum en el dato : 41df7634
checksum calculado  : 7db967d1
coincide            : False
```

### La aritmética — con una corrección a mi primera versión

> **Corrección mía.** En la primera versión de este informe escribí que "un hit era lo esperado". **Es más matizado y lo corrijo.**

| | |
|---|---|
| Probabilidad de padding PKCS#7 válido por azar | 0,003922 (**1 en 255**), dominada por `pad = 1` |
| Pruebas del Exp 225 (425 candidatos × 4 candados × 2 KDF) | 3.400 |
| **Falsos positivos de padding esperados** | **13,3** |
| De esos, los que además caen en `is_wif` (primer byte `5`/`K`/`L` = 3/256) | **0,156** |
| **P(al menos uno), Poisson λ = 0,156** | **14 %** |

Así que **no era "lo esperado": era un suceso del 14 %.** Poco común, pero muy lejos de ser evidencia. El padding de ese plano era de **1 byte** (79 de 80), el caso más probable con diferencia.

**Lo que prueba que es falso positivo son las tres validaciones de contenido** (48/79 caracteres fuera de base58, checksum `41df7634` frente a `7db967d1` calculado, ratio imprimible 0,49), **no la aritmética.**

> **Y otra corrección mía:** también anoté `is_pad16_64 = (pad == 16 and len(clean) == 64)` como criterio roto. **No lo es.** Exige que los 16 últimos bytes valgan `0x10`, o sea (1/256)¹⁶ ≈ 3·10⁻³⁹: imposible por azar. Mi cálculo de 1/256 para ese criterio estaba mal. Los criterios sanos de ese bloque son `is_hex_64`, `is_pad16_64` e `is_english`; el único roto es `is_wif`.

> **🐞 Defecto a corregir en el Exp 225 (no lo toqué):** su test `is_wif` produce un falso positivo cada ~256 intentos. Para que sirva necesita validar el alfabeto base58, el byte de versión `0x80` y el checksum de 4 bytes — como hace el barrido WIF que corrí ayer, cuyo falso positivo es 1 en 2³².

---

## 2. Qué cambia y qué no con el dato bueno — medido, no supuesto

El defecto era **intercambiar dos letras contiguas** (posiciones 12 y 13: `…ccbe`**`gb`**`ih…` en vez de `…ccbe`**`bg`**`ih…`). Eso tiene una consecuencia matemática precisa.

### NO cambia nada de esto (una transposición no altera los conteos)

| Métrica | Canónico | Mutado | |
|---|---|---|---|
| Frecuencias de letras | `a:3 b:25 c:8 d:4 e:18 f:10 g:10 h:8 i:5` | idénticas | ✅ |
| χ² contra uniforme | 40,2418 | 40,2418 | **idéntico** |
| Índice de coincidencia de letras | 0,150916 | 0,150916 | **idéntico** |
| Longitud, alfabeto, formas 7×13 y 13×7 | — | — | idénticos por construcción |

**Consecuencia:** mi medición del χ² de `dbbi` (40,2) y todo análisis de frecuencias de letra **no se ven afectados**. Habrían dado lo mismo con el dato malo. `analizar_split_be.py` reejecutado lo confirma: `b: 25 (27,5 %), e: 18 (19,8 %)…`, exactamente los conteos del json.

### SÍ cambia esto

| Métrica | Cambio |
|---|---|
| Bigramas | **6 de 43** cambian: `bg` 1→2, `bi` 2→1, `eb` 4→5, `eg` 4→3, `gb` 3→2, `gi` 1→2 |
| Entero en base 9 y base 10 | Distinto → **bytes distintos** |
| `sha256(dbbi)` | `71fe4625…` frente a `7eb055e8…` → **completamente distinto** |
| **Tokenizaciones prefix-free** | **36 de 36 pares de prefijos dan una tokenización DISTINTA (100 %)** |

**Consecuencia, y es la importante:** todo el análisis de **straddling, VIC, trifid, polybius e IC de tokens** de `dbbi` se hizo sobre tokenizaciones equivocadas. Y todo script que usara `dbbi` como contraseña estaba probando una cadena que **no existe** — es decir, había un bolsillo de **candidatos nunca probados**.

---

## 3. Reejecución: 7.000 candidatos recuperados, 0 hits reales

Corrí los scripts afectados que hacen descifrado, con el `dbbi` bueno:

| Script | Candidatos | Hits reales |
|---|---|---|
| `experimento_227_shabef_beaufort_y_factores_primos.py` | 5.173 | **0** |
| `experimento_229_descifrado_dbbi_faed_y_llaves_cruzadas.py` | 1.014 | **0** |
| `experimento_222_puerta_1_4_21_y_zeroed_out.py` | 730 | **0** |
| `experimento_225_abba_mask_y_linux_pipes.py` | 425 | **0** (1 falso positivo, auditado arriba) |
| `experimento_228_sadboard_28_triangulo_91_y_faed95.py` | 151 | **0** |
| `test_zero_char_dbbi.py` | 9 variantes | **0** (ratios 0,32–0,39: ruido) |
| **Total** | **~7.500** | **0** |

Y los de análisis puro (`analizar_straddling_ic.py`, `analizar_tokens_bd.py`, `analizar_split_be.py`) corren y dan cifras coherentes con el dato canónico.

**Veredicto: el defecto no escondía la respuesta.** El bolsillo de candidatos sin probar ya está probado y está vacío.

---

## 4. Lo que sigue sin verificar

| Pendiente | Por qué |
|---|---|
| **`hill_climbing_straddling.py`, `test_vic_dbbi_exact.py`, `test_trifid_keyed.py`, `test_base9_bijective.py`, `test_primos_2357_dbbi.py`, `test_primos_binarios.py`, `test_vic_1_4_dbbi.py`** | No los reejecuté en este pase. Compilan y tienen el dato bueno, pero **sus conclusiones previas siguen siendo las del dato malo**, y por la tabla de arriba sabemos que **sus tokenizaciones cambian al 100 %**. Son los que de verdad hay que rehacer |
| `experimento_55_cosmic_recipe_addresses.py` | Corrió sin imprimir nada que pudiera capturar con mi filtro. No sé qué hace ni si concluye algo |
| **El sanitizador se auto-mutiló** | Procesó su propia carpeta incluyéndose a sí mismo y reemplazó su literal de búsqueda. Hoy sus dos variables son idénticas (`mutated = canonical = 'ccbegbih'`) y su mensaje dice *"de ccbegbih -> ccbegbih"*. Ya hizo el trabajo, pero no documenta qué arregló y si se vuelve a ejecutar no hace nada |
| Los otros ~800 scripts | Audité los literales de `dbbi` y `faed` en todos (53 de 53 canónicos ahora), pero no la lógica de cada uno. El `is_wif` roto del Exp 225 sugiere que puede haber más oráculos mal calibrados |

---

## 5. La lección, que es la que importa

El Exp 225 celebró con tres emojis un plano de ruido binario con el checksum roto. **Un oráculo mal calibrado no es un detalle: convierte el azar en "hallazgo".** Es el mismo mecanismo que fabricó `POINT TO YIN` (un solver entrenado con la frase que buscaba) y el mismo que casi me hizo decirte que tu `70×70` estaba mal.

La regla que lo atrapa, las tres veces, es la misma: **antes de celebrar, calcular cuántos aciertos produce el azar.** Aquí eran 13,3 esperados; salió 1.
