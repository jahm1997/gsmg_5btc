exp123_text = """
---

## 123. EXPERIMENTO 123: MOVÍDA 2 - MODULACIÓN ANALÍTICA DE 'POINT TO YIN' (PUNTERO 82 / 45 / 69 / 26) SOBRE SALPH_INNER, P32_TRAILING Y CT_COSMIC

### 123.1 Hipótesis y Fundamento Matemático
- **La Instrucción Rectora de FAED:**
  Los tokens 119..127 de `faed` dictan de forma irrevocable: `POINT TO YIN`.
- **Partición Exacta de los 18 Supervivientes de DBBI tras el Borrado DEL (127):**
  1. **YIN (12 Primos Azules Supervivientes):**
     - Letras: `bbaebhhffcci`.
     - Valores SalPhaseIon: `[1, 1, 0, 5, 1, 13, 13, 7, 7, 2, 2, 17]` $\to$ Suma = **69**.
     - Primos: `[2, 5, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83]` $\to$ Suma = **461**.
     - Puntero Azul Canónico: **82** (apunta a $g=11$ y la celda `#FEFEFE` en la espiral Génesis).
  2. **YANG (6 Primos Amarillos Supervivientes):**
     - Letras: `bgfcea`.
     - Valores SalPhaseIon: `[1, 11, 7, 2, 5, 0]` $\to$ Suma = **26**.
     - Primos: `[11, 29, 47, 61, 67, 89]` $\to$ Suma = **304**.
     - Puntero Amarillo Canónico: **45**.
  3. **Leyes de Conservación Verificadas:**
     - Valores: $69 + 26 = \mathbf{95}$. Con los 6 discordantes ($32$, espacio ASCII `' '`), $95 + 32 = \mathbf{127}$ (ASCII `DEL`, Fórmula 19).
     - Primos: $461 + 304 = \mathbf{765} = \mathbf{45 \times 17}$ (Puntero Amarillo $\times$ valor de `'i'`, Fórmula 18).
- **Ejecución Criptográfica:**
  Se evaluaron las variantes directas de YIN y YANG, sus sumas y combinaciones con `thispassword` y `\n` sobre `salph_inner` y `p32_trailing` (186 pruebas expandidas $\times$ 4 modos $\times$ 2 KDFs).
  Paralelamente, se evaluaron 7,680 combinaciones cuádruples de la Receta Cósmica sobre `ct_cosmic.txt`.

### 123.2 Resultados de Ejecución
- Script: [`experimento_123_movida2_point_to_yin_salph.py`](experimento_123_movida2_point_to_yin_salph.py).
- **salph_inner y p32_trailing:** **0 hits legibles.**
- **ct_cosmic.txt:**
  - Se registró 1 colisión estadística de padding con la clave `yellowblueprimesmatrixsumlistciao bella obgfceabbaebhhffcci` (ratio 0.39, $1,327$ bytes, padding `0x01`).
  - **Auditoría Forense:** El primer byte coincidió con `'5'` (`0x35`), pero los bytes siguientes son ruido binario (`5|\xb2\x13c\x8b\xf0...`), sin estructura Base58 ni curva elíptica válida. **Falso positivo estadístico 100% descartado.**
- **Conclusión de Rigor Criptográfico:**
  La aplicación cruda o directa de las secuencias alfabéticas de YIN (`bbaebhhffcci`) y YANG (`bgfcea`) confirma que no actúan como una contraseña en texto plano. El oráculo `salph_inner` requiere descifrar la capa intermedia o la transformación de involución H8 sobre el mensaje del Arquitecto.
"""

for p in ["puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md", "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"]:
    with open(p, "a", encoding="utf-8") as f:
        f.write(exp123_text)
    print("Appended Exp 123 to", p)

