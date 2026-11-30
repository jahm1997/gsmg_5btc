# INVENTARIO MAESTRO DE FÓRMULAS — GSMG.IO (5 BTC)

Este documento separa estrictamente lo que está **100% verificado criptográficamente (SHA-256 / AES / decodificación exacta)** de las **hipótesis exploratorias** que no han abierto ningún candado.

---

## 1. VERDAD VERIFICADA (Fases 0 $\to$ 3.2 y Decodificadores Reales)

### 1.1 Cadena de Fases Abiertas (Verificada en `ct_phase2.txt`, `ct_phase3.txt`, `ct_phase32.txt`)
| Fase / Salto | Mecanismo Verificado | Resultado / Llave Exacta |
| :--- | :--- | :--- |
| **Fase 0 (`puzzle.png`)** | Espiral antihoraria 14×14 (192 bits = 24 bytes ASCII; 7 bits B/N + 8vo bit Azul=1 / Amarillo=0) | `gsmg.io/theseedisplanted` |
| **Fase 1 (`theseedisplanted`)** | 8 tarjetas (*The Warning - Logic*) $\to$ form oculto | `theflowerblossomsthroughwhatseemstobeaconcretesurface` (`sha256: 5ac40783...`) $\to$ `gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself` |
| **Fase 2 (`ct_phase2.txt`)** | Cita de The Matrix Reloaded | `causality` (`sha256: eb3efb51...`) |
| **Ecuación Fase 2 (`# X 2 S H 4 Y 0 Q B 15 #`)** | `S=32` (Klingon), `H=42` (Guía del Autoestopista), `Q=82` (`i/w` bajo `8/2` en teclado QWERTY), `B=25` (`i5 - i = 5`, $5^2=25$) + reversa (*worst gear*) | `# 51 52 28 0 Y 4 24 23 2 X #` $\to$ **51°52'28.0"N 4°24'23.2"E** (oficinas de SafeNet en Países Bajos) |
| **Fase 3 (`ct_phase3.txt`)** | 7 partes (`causality` + `Safenet` + `Luna` + `HSM` + `11110` + `0x736B6E61...656854` + FEN `B5KR/1r5B/2R5/... b - - 0 1`) | `sha256: 1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5` |
| **Fase 3.2 (`ct_phase32.txt`)** | 3 preguntas de `ct_phase3.txt` con `/(aa,connected enf)` | `jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple` (`sha256: 250f3772...`) |
| **Salto Decentraland $\to$ SalPhaseIon** | `HASHTHETEXT` en mayúsculas exactas, sin punto en `GSMG.IO`, + dirección BTC | `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` $\to$ `sha256: 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` |

### 1.2 Fórmulas y Decodificadores Verificados en `formulas/`
| Script | Qué hace (100% reproducible) | Estado |
| :--- | :--- | :--- |
| [`formula_1_abba1_matrixsumlist.py`](formula_1_abba1_matrixsumlist.py) | `abba1` (104 bits, `a=0, b=1`) $\to$ **`matrixsumlist`** | ✅ Verificado |
| [`formula_2_agda_lastwordsbeforearchichoice.py`](formula_2_agda_lastwordsbeforearchichoice.py) | `agda` (63 letras, `a..i,o -> 1..9,0` $\to$ Hex $\to$ ASCII) $\to$ **`lastwordsbeforearchichoice`** | ✅ Verificado |
| [`formula_3_cfob_thispassword.py`](formula_3_cfob_thispassword.py) | `cfob` (29 letras, `a..i,o -> 1..9,0` $\to$ Hex $\to$ ASCII) $\to$ **`thispassword`** | ✅ Verificado |
| [`formula_4_enter_binary.py`](formula_4_enter_binary.py) | `abba2` (40 bits, `a=0, b=1`) $\to$ **`enter`** | ✅ Verificado |
| [`formula_5_matrixsumlist_genesis_grid.py`](formula_5_matrixsumlist_genesis_grid.py) | Sumas de filas y columnas del tablero Génesis 14×14 $\to$ **`6108766549978798108108736759668`** | ✅ Verificado |
| [`formula_6_yellowblueprimes_genesis.py`](formula_6_yellowblueprimes_genesis.py) | Extracción de las 24 celdas coloreadas (9 Amarillas, 15 Azules) de la matriz Génesis | ✅ Verificado |
| [`formula_15_paridad_theseedisplanted_genesis.py`](formula_15_paridad_theseedisplanted_genesis.py) | Demuestra que los 24 colores de Génesis son el LSB de `gsmg.io/theseedisplanted` (24/24) | ✅ Verificado |
| [`formula_16_decodificacion_integral_genesis_semilla_ascii.py`](formula_16_decodificacion_integral_genesis_semilla_ascii.py) | Decodificación completa de los 192 bits de Génesis + anomalía `#FEFEFE` en $(7,4)$ | ✅ Verificado |

---

## 2. HIPÓTESIS EXPLORATORIAS / NO CONFIRMADAS (0 hits AES)

Los siguientes scripts de este directorio son **análisis estadísticos o hipótesis exploratorias** que **NO** han decodificado texto legible confirmado ni han abierto ninguno de los 3 candados restantes (`ct_salphaseion.txt`, `ct_p32_trailing.txt`, `ct_cosmic.txt`):

- [`formula_7_mascara_matrixsumlist_dbbi_espacio32.py`](formula_7_mascara_matrixsumlist_dbbi_espacio32.py) — Hipótesis exploratoria sobre `dbbi`.
- [`formula_8_faed_tablero_vic_point_to_yin.py`](formula_8_faed_tablero_vic_point_to_yin.py) — Hipótesis Straddling Checkerboard sobre `faed` (`POINT TO YIN`, etc.).
- [`formula_9_genesis_bit8_antidiagonal13.py`](formula_9_genesis_bit8_antidiagonal13.py) — Observación geométrica sobre la antidiagonal de Génesis.
- [`formula_10_simetria_6_y_segmentacion_espacio32.py`](formula_10_simetria_6_y_segmentacion_espacio32.py) — Segmentación exploratoria de `dbbi`.
- [`formula_11_extremos_simetricos_ae_ia.py`](formula_11_extremos_simetricos_ae_ia.py) — Simetría exploratoria en extremos de `dbbi`.
- [`formula_12_trio_inicial_bbb_y_suma18.py`](formula_12_trio_inicial_bbb_y_suma18.py) — Conteo exploratorio en `dbbi`.
- [`formula_13_entrelazado_matrixsumlist_dbbi_196.py`](formula_13_entrelazado_matrixsumlist_dbbi_196.py) — Aritmética exploratoria (`101 + 95 = 196`).
- [`formula_14_rayo_5btc_diagonal_c_minus_r_5.py`](formula_14_rayo_5btc_diagonal_c_minus_r_5.py) — Observación diagonal en Génesis.
- [`formula_17_faed_know_hint_four_the.py`](formula_17_faed_know_hint_four_the.py) — Anclajes VIC exploratorios en `faed`.
- [`formula_18_factorizacion_765_puntero_amarillo.py`](formula_18_factorizacion_765_puntero_amarillo.py) — Factorización exploratoria (`765 = 45 × 17`).
- [`formula_19_involucion_h8_color_ascii127_del.py`](formula_19_involucion_h8_color_ascii127_del.py) — Transformación H8 exploratoria sobre `0xf6fec2`.
- [`formula_20_teoria_del_todo_ecuacion_toe_invariante_104.py`](formula_20_teoria_del_todo_ecuacion_toe_invariante_104.py) — **REFUTADA:** Usaba `H=-42, X=137, B=26` para construir el "Invariante 104", cuando la solución real verificada en `hj_docs_WALKTHROUGH.md` (§2.4) es `S=32, H=42, Q=82, B=25` en reversa = coordenadas `51°52'28.0"N 4°24'23.2"E` (SafeNet).

---

## 3. ESLABONES GENUINAMENTE ABIERTOS (Pendientes de Resolución Paso a Paso)

1. **Fase 3.2 (`ct_phase32.txt`) $\to$ `ct_p32_trailing.txt`:** Bloque mixto/EBCDIC (~1.9 KB) + secuencia `1516594312...` + acertijo *"A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."*
2. **Sopa de SalPhaseIon (`dbbi` y `faed`):** Algoritmo exacto pendiente (si aplica), distinto del método `BigInt -> Hex -> ASCII` usado en `agda` y `cfob`.
3. **`salph_inner` (`ct_salphaseion.txt`):** Envuelto por `thispassword | shabef ourfirsthintisyourlastcommand [BLOB1] enter [BLOB2] shabef anstoo`.
4. **`ct_cosmic.txt` y `yinyang`:** Según `#39237`, `yinyang` corresponde a *"the next phase"* tras descifrar un contenedor AES previo.
