#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os

doc_gran_libro = """

### Experimento 179: Sub-Paso 2.1 — Aritmética Fundamental entre Yellow (479) y Blue (484) contra `salph_inner` y `ct_cosmic.txt`

- **Fecha:** 2026-11-11
- **Hipótesis del Investigador:** Se evaluaron las operaciones aritméticas escalares básicas entre Yellow (479, suma de los 9 números primos en celdas amarillas) y Blue (484, suma de los 15 números primos en celdas azules):
  1. Diferencia fundamental: $484 - 479 = 5$ (coincidente con los 5 BTC del premio).
  2. Producto: $479 \\times 484 = 231,836$.
  3. Suma combinada: $479 + 484 = 963$.
  4. Formas con separadores canónicos: `479-484`, `484-479`, `479:484`, `479 484`, `479,484`, `479_484`.
  5. Ensamble con la Receta Cósmica canónica (3 ingredientes): $[\\text{forma aritmética}] + [\\text{matrixsumlist}] + [\\text{ciaobellao}]$, con variantes de orden y separadores.
  6. Cruces con `salph_inner`: prefijos `thispassword` / `this password`.
- **Oráculo Multicapa Calibrado:** Claves SECP256k1 de 32B ($0 < k < n$) verificadas contra $W_1$ y $W_2$, WIF, Hex, texto imprimible y contenedor anidado. Control positivo plantado verificado.
- **Espacio y Operaciones:** 343 candidatos base $\\times$ 4 modos D2 $\\times$ KDFs EVP SHA-256, EVP MD5 y RAW AES sobre `salph_inner` y `ct_cosmic` = **8,226 operaciones AES-256-CBC**.
- **Resultado:** **0 hits reales**. Paddings PKCS#7 válidos: 34 (20 en `salph_inner`, 14 en `ct_cosmic`). **Control positivo: VISTO Y CONFIRMADO**.

### Experimento 180: Sub-Paso 2.2 — Curva Elíptica SECP256k1 con Yellow (479) y Blue (484) contra Wallets y Candados

- **Fecha:** 2026-11-11
- **Hipótesis del Investigador:** Se investigó la estructura algebraica de grupo en la curva elíptica SECP256k1 inducida por los escalares de Yellow (479) y Blue (484):
  1. Puntos elípticos calculados: $P_{479} = 479 \\cdot G$, $P_{484} = 484 \\cdot G$, $P_{5} = 5 \\cdot G$, $P_{963} = 963 \\cdot G$, $P_{231836} = 231836 \\cdot G$, más los puntos individuales de los 9 primos amarillos ($11, 23, 29, 47, 61, 67, 73, 79, 89$) y los 15 primos azules ($2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83$).
  2. Extracción de coordenadas afines $(X, Y)$ en formato de 32 bytes y hex (64 caracteres):
     - $P_{479} X$: `4da26ece9ad4600338bdf68b852a2cbe18225f2e2d6d5e626db57235fb3a9d45`
     - $P_{484} X$: `cafe3746efcaafe3b3e13d57ffa0426760c6d5b0606b539cbcf42c13d789073c`
     - $P_{5} X$: `2f8bde4d1a07209355b4a7250a5c5128e88b84bddc619ab7cba8d569b240efe4`
  3. Verificación directa sobre Wallets $W_1$ (GSMG: `1GSMG1JC...`) y $W_2$ (Lucy: `17ucy1K9...`): 475 escalares únicos probados en formato comprimido y descomprimido $\\to$ **0 coincidencias** (descarta claves triviales lineales en la curva).
  4. Combinaciones lineales en el grupo ($a \\cdot P_Y + b \\cdot P_B$ para $a, b \\in [-10, 10]$), operaciones afines entre coordenadas ($X_Y \\oplus X_B$, $(X_Y + X_B) \\pmod N$, $(X_B - X_Y) \\pmod N$, concatenaciones binarias y hex).
  5. Ensambles con la Receta Cósmica ($[X] + [\\text{matrixsumlist}] + [\\text{ciaobellao}]$) y estructura `shabef`.
- **Oráculo Multicapa Calibrado:** Evaluación simultánea sobre `salph_inner` (80B), `ct_cosmic.txt` (1328B) y `ct_p32_trailing.txt` (80B) mediante OpenSSL EVP SHA-256, EVP MD5 y RAW AES.
- **Espacio y Operaciones:** 1,147 candidatos transformados $\\to$ **7,761 operaciones AES-256-CBC ejecutadas**.
- **Resultado:** **0 hits reales**. Paddings PKCS#7 válidos: 30 (todos auditados por el oráculo). **Control positivo: VISTO Y CONFIRMADO (Ratio 1.00, Racha 58)**.
"""

doc_race = """

### Sección 74: Experimento 179 — Sub-Paso 2.1: Aritmética Fundamental entre Yellow (479) y Blue (484)
- **Fecha:** 2026-11-11
- **Hipótesis:** Operaciones aritméticas escalares básicas entre Yellow (479, suma de 9 primos de celdas amarillas) y Blue (484, suma de 15 primos de celdas azules): resta $484 - 479 = 5$ (5 BTC), producto $479 \\times 484 = 231,836$, suma $479 + 484 = 963$, concatenaciones formales y ensamble con Receta Cósmica de 3 ingredientes sobre `salph_inner` y `ct_cosmic.txt`.
- **Evaluación:** 343 candidatos base $\\times$ 4 modos D2 $\\times$ KDFs EVP SHA-256, EVP MD5 y RAW AES = **8,226 operaciones AES-256-CBC**.
- **Resultado:** 0 hits reales. Paddings válidos: 34. Control positivo verificado exitosamente.


### Sección 75: Experimento 180 — Sub-Paso 2.2: Curva Elíptica SECP256k1 con Yellow (479) y Blue (484)
- **Fecha:** 2026-11-11
- **Hipótesis:** Puntos elípticos $P = k \\cdot G$ derivados de Yellow (479), Blue (484), diferencia (5), suma (963), producto (231836), y los 24 primos individuales. Coordenadas afines $(X, Y)$, claves públicas (33B/65B), combinaciones lineales de puntos ($a P_Y + b P_B$), y operaciones modulares entre coordenadas ($X_Y \\oplus X_B$, $X_Y + X_B$). Verificación directa de 475 escalares sobre Wallets $W_1$ (GSMG) y $W_2$ (Lucy), y descifrado sobre `salph_inner`, `ct_cosmic` y `ct_p32_trailing`.
- **Evaluación:** 1,147 candidatos transformados probados sobre los 3 oráculos (EVP SHA-256, EVP MD5, RAW AES) = **7,761 operaciones AES-256-CBC**.
- **Resultado:** 0 hits en Wallets (0 direct matches), 0 hits en candados AES. Paddings válidos: 30. Control positivo verificado exitosamente (Ratio 1.00, Racha 58). Total acumulado Punto 2 (Sub-pasos 2.1 y 2.2): **15,987 operaciones AES**.
"""

doc_panorama = """

### Sección 61: Experimento 179 — Sub-Paso 2.1: Aritmética Fundamental entre Yellow (479) y Blue (484)
- **Fecha:** 2026-11-11
- **Resumen:** Evaluación exhaustiva de relaciones escalares ($5$, $231836$, $963$, concatenaciones) y ensamble de Receta Cósmica sobre `salph_inner` y `ct_cosmic.txt`. **8,226 operaciones AES**. 0 hits reales. Control positivo verificado.

### Sección 62: Experimento 180 — Sub-Paso 2.2: Curva Elíptica SECP256k1 con Yellow (479) y Blue (484)
- **Fecha:** 2026-11-11
- **Resumen:** Cálculo de puntos afines $P = k \\cdot G$ sobre la curva elíptica de Bitcoin para Yellow (479), Blue (484), diferencia (5), suma (963), producto (231836) y los 24 primos de celdas coloreadas. Verificación directa de 475 escalares sobre las direcciones de las wallets GSMG y Lucy (0 hits). Descifrado multicapa de coordenadas $X$, $Y$, claves públicas comprimidas y combinaciones lineales sobre `salph_inner`, `ct_cosmic` y `ct_p32_trailing` (**7,761 operaciones AES**). 0 hits reales, 30 paddings válidos, control positivo verificado al 100%.
"""

# 1. Update puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md
p1 = "puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"
with open(p1, "a", encoding="utf-8") as f:
    f.write(doc_gran_libro)
print("Actualizado:", p1)

# 2. Update root EL_GRAN_LIBRO_DE_FALLOS_GSMG.md
p2 = "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"
with open(p2, "a", encoding="utf-8") as f:
    f.write(doc_gran_libro)
print("Actualizado:", p2)

# 3. Update solution_race.md
p3 = "puzzles/gsmg_5btc/formulas/solution_race.md"
with open(p3, "a", encoding="utf-8") as f:
    f.write(doc_race)
print("Actualizado:", p3)

# 4. Update PANORAMA_MAESTRO_DEFINITIVO_GSMG.md
p4 = r"C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md"
with open(p4, "a", encoding="utf-8") as f:
    f.write(doc_panorama)
print("Actualizado:", p4)

