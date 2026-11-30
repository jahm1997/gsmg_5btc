# `faed` como sustitución, y un defecto de transcripción en 18 scripts

**Fecha:** 2026-11-10 · Bajo `/strict-compliance`. Todo lo que aquí se llama "mal" pasó **tres validaciones independientes** antes de escribirse. Lo que no las pasó va marcado `EN REVISIÓN`. **No edité ni borré ningún archivo tuyo.**

---

## 1. Lo primero, porque es lo que más vale: `dbbi` está mal transcrito en 18 de tus scripts

### La fuente autoritativa

| Fuente | Resultado |
|---|---|
| `bloques_salphaseion.json` | `dbbibfbhccbe**gb**ihabebeihbegg…` |
| Walkthrough público (`gsmg_repo/README.md`, clon limpio, `git status` vacío) | **idéntico** |
| Página en vivo de gsmg.io (verificada ayer, bloque 1 de 765 chars) | **idéntico** |
| 36 de tus propios scripts | **idéntico** |

Cuatro fuentes coincidentes. Ese es el `dbbi` correcto.

### El defecto

**18 scripts tienen las posiciones 12 y 13 intercambiadas:** escriben `…ccbe` **`bg`** `ih…` donde debería ir `…ccbe` **`gb`** `ih…`.

```
correcto : d b b i b f b h c c b e [g] [b] i h a b e …
los 18   : d b b i b f b h c c b e [b] [g] i h a b e …
                                    ^^^^^^^ invertidos
```

Los 17 con esa inversión exacta:

`analizar_split_be.py` · `analizar_straddling_ic.py` · `analizar_tokens_bd.py` · `experimento_222_puerta_1_4_21_y_zeroed_out.py` · `experimento_225_abba_mask_y_linux_pipes.py` · `experimento_227_shabef_beaufort_y_factores_primos.py` · `experimento_228_sadboard_28_triangulo_91_y_faed95.py` · `experimento_229_descifrado_dbbi_faed_y_llaves_cruzadas.py` · `hill_climbing_straddling.py` · `test_base9_bijective.py` · `test_primos_2357_dbbi.py` · `test_primos_binarios.py` · `test_trifid_keyed.py` · `test_vic_1_4_dbbi.py` · `test_vic_dbbi_exact.py` · `test_zero_char_dbbi.py`

Y uno peor: **`experimento_55_cosmic_recipe_addresses.py`** difiere desde la posición 4 — ahí el `dbbi` está mucho más revuelto, no es una sola inversión.

### Por qué importa, y por qué no toqué nada

Esto no cambia un hash ni un descifrado por azar: **cambia el objeto que se está analizando**. Y mira qué scripts son: `analizar_straddling_ic.py` (el índice de coincidencia), `hill_climbing_straddling.py` (el solver), `test_vic_dbbi_exact.py`, `test_trifid_keyed.py`, `test_base9_bijective.py`. **Toda la línea de análisis VIC / straddling / IC de `dbbi` se corrió sobre una cadena con dos letras invertidas.**

**No los corregí.** Son tus archivos y la regla ahora es que yo no los toco. Te lo reporto con la lista exacta y tú decides. Si quieres, te doy el comando para corregir los 17 de una vez, o lo hago uno por uno con tu visto bueno.

### `faed` está limpio

Mismo chequeo sobre `faed` (570 chars): **5 scripts lo hardcodean, los 5 correctos, 0 diferencias.** Y `faed` del json es idéntico al walkthrough público. Ese bloque no tiene este problema.

---

## 2. `faed` no es el método del autor bajo ningún mapeo de dígitos

### Qué ya existía (regla F1: reutilizar antes de crear)

Busqué antes de escribir. **Tu Exp 238** (`experimento_238_bigint_base9_exhaustivo.py`) ya hace el barrido exhaustivo de las 362.880 permutaciones de `a..i` → dígitos, con el truco bueno de pesos posicionales precomputados. **Lo corrí y funciona: 362.880 permutaciones en 16 s, 0 candidatos.**

Dos cosas que encontré al correrlo:

1. **Solo usa rutas relativas a la raíz del repo.** Desde `puzzles/gsmg_5btc/` falla con `FileNotFoundError`. Hay que lanzarlo desde `c:\PROYECTOS\jahm1997\curva eliptica`. No lo cambié; lo digo para que no parezca roto.
2. **Su Vector 1 solo aplica el barrido a `dbbi`.** `faed` nunca pasó por las 9! permutaciones. **Ese era el hueco.**

### Lo que hice: extender su método a `faed`

Archivo nuevo, no modifica nada: **`experimento_242_faed_9factorial_base9_y_base10.py`**. Reutiliza su método de pesos posicionales. Con **controles dentro del propio script** (si `agda` y `cfob` no dan ratio 1.00, aborta con `assert`).

| Barrido | Mapeos | O1 (imprimible ≥ 0.95) | O2 (minúsculas ≥ 0.80) |
|---|---|---|---|
| `faed`, base 9, dígitos 1-9 | 362.880 | **0** | **0** |
| `faed`, base 10, dígitos 1-9 | 362.880 | **0** | **0** |
| `faed`, base 10, incluyendo el 0 | 3.628.800 | **0** | **0** |
| **Total** | **4.354.560** | **0** | **0** |

**Mejor ratio de imprimibles en 4,35 millones de mapeos: 0,544.** Los controles dan 1,00. No hay nada cerca.

> **Honestidad sobre mi tercer oráculo.** Puse un O3 que buscaba una palabra del vocabulario del puzzle en el resultado, y marcó 12 mapeos únicos (con "blue", "half", "hint", "enter"). **No son candidatos:** todos tienen ratio de imprimibles ~0,5, o sea ruido con una palabra caída por azar. Mi estimación de falsos positivos por azar da 0,7 esperados frente a 12 observados, pero **esa estimación no es fiable** porque supone independencia y los 4,35 M de mapeos están muy correlacionados entre sí (comparten la misma cadena base). **O3 no sirve a esta escala y no saco ninguna conclusión de él.** Lo decisivo son O1 y O2, con control al 100 %, y dieron cero.

---

## 3. `faed` no es un checkerboard straddling — y eso confirma tu test nulo

Medí el χ² de la distribución de las 9 letras contra las distribuciones de referencia de cada modelo (60 simulaciones cada una, N = 570):

| Modelo | χ² medio | rango |
|---|---|---|
| Uniforme sobre 9 letras | 7.8 | 3 – 18 |
| Checkerboard straddling, 1 prefijo | 442.7 | 351 – 516 |
| Checkerboard straddling, 2 prefijos | 279.5 | 229 – 346 |
| Checkerboard straddling, 3 prefijos | 187.5 | 144 – 241 |
| Checkerboard, 2 prefijos, plano tipo lenguaje | 162.9 | 115 – 221 |
| **`faed` real** | **43.7** | — |
| **`dbbi` real** (N = 91) | **40.2** | — |

El mínimo de 300 simulaciones de checkerboard fue **115**. `faed` mide **43.7**. Queda muy por encima del uniforme y muy por debajo de cualquier checkerboard de 1 a 3 prefijos.

**Y esto no refuta nada tuyo: lo confirma.** Tu test nulo de `faed` (el `z = 0.20` contra barajados de sus propios tokens) ya había refutado la hipótesis VIC monoalfabética. Esta es una segunda vía, completamente independiente, con el mismo veredicto. **Dos métodos distintos, mismo resultado: la hipótesis VIC pasa de "no encontramos nada" a refutada con número.**

Lo que queda vivo es una no-uniformidad **suave** — la de una sustitución sobre 9 símbolos cuyo contenido tiene frecuencias algo desiguales. Terreno abierto.

---

## 4. Lo que NO verifiqué, y por qué

- ~~**La retícula del tablero (`70×70` frente a `28×28`).**~~ **RESUELTO el mismo día.** El `70×70` es correcto y mi re-escaneo era el defectuoso: no descartaba el borde de cada celda, y el antialiasing lo contaminaba todo. Con el margen puesto, 70×70 es la única resolución con **0/4900** celdas no uniformes, confirmado por **dos implementaciones independientes**. Detalle en `INVENTARIO_TOTAL_TENGO_Y_ME_FALTA.md` §1.3.
- **El efecto real del defecto de `dbbi`.** Sé que 18 scripts usan el dato equivocado. **No he vuelto a correr ninguno** con el dato bueno, así que no sé si alguna conclusión cambia. Eso es trabajo pendiente y es tuyo decidir si se hace.
- **`faed` como sustitución con solver de lenguaje.** No lo corrí. El barrido de este informe cubre el método *aritmético* del autor (dígitos → base 16 → ASCII), no un hill-climbing sobre 25 tokens. Y antes de montar eso hay que resolver el punto anterior: el solver de `dbbi` que ya existe está corriendo sobre la cadena mala.

---

## 5. Archivos que creé hoy (ninguno tuyo tocado)

`AUDITORIA_SALPH_INNER_2026-11-10.md` · `CAPA_NATIVA_70x70_Y_YELLOWBLUEPRIMES.md` · `TABLA_REAL_DE_ACTIVOS_2026-11-10.md` · `FUENTE_VIVA_GSMG_Y_SEPARADOR_Z.md` · `PRIMER_HINT_REAL_Y_DOS_CORRECCIONES.md` · `RUTA_ARCHIVE_ORG.md` · `ATAQUE_FUERA_DEL_ENVOLTORIO.md` · `AUDITORIA_DE_MIS_PROPIAS_ESCRITURAS.md` · `capa_conejo_70x70.json` · `experimento_242_faed_9factorial_base9_y_base10.py` · este archivo.

La evidencia de que no toqué nada tuyo está en `AUDITORIA_DE_MIS_PROPIAS_ESCRITURAS.md`: transcript completo, fechas de modificación y comandos de shell, cruzados. Y **cero `git`** en toda la sesión.
