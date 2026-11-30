import re

sec_libro = """

## 156. Experimento 156: Geometría Dual del Triángulo Génesis 14x14 (T13 = 91) y Antisimetría 42

### 156.1 Planteamiento e Hipótesis
Auditoría matemática de la dualidad triangular en la matriz $14 \\times 14$ de Génesis ($T_{13} = 91$):
- Triángulo superior ($r < c$, 91 celdas $\\longleftrightarrow$ longitud exacta de `dbbi`).
- Triángulo inferior dual ($r > c$, 91 celdas).
- Diagonal principal ($r = c$, 14 celdas balanceadas con 7 unos y 7 ceros).
- Antisimetría XOR en $\\mathbb{F}_2$: $M[r, c] \\oplus M[c, r]$ para $r < c$ contiene exactamente **42 unos** (La Respuesta Universal de la Guía del Autoestopista Galáctico / Fase 2).
- Mapeo 7-bit ASCII: Como $91 = 13 \\times 7$, cada secuencia de 91 bits produce exactamente **13 caracteres ASCII puros** (en analogía con la Fila 4 `gebebbg` $= 127 = \\text{DEL}$).
- Proyecciones sobre `dbbi`: partición en 42 caracteres (`dbbi_xor1`, suma de dígitos 195) y 49 caracteres (`dbbi_xor0`, suma de dígitos 227).

### 156.2 Ejecución y Resultados
- **Script:** [`experimento_156_triangulo_dual_genesis_91.py`](experimento_156_triangulo_dual_genesis_91.py).
- **Candidatos evaluados:** 109 passphrases directas + 425 combos cósmicos.
- **Operaciones AES:** **1,504 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `ct_cosmic` (KDFs `sha256` y `md5`).
- **Resultado:** 0 hits legibles.

### 156.3 Conclusión y Teorema
La relación $T_{13} = 91$ entre `dbbi` y el triángulo de Génesis es una correspondencia de partición espacial, pero los 91 bits del triángulo inferior o la antisimetría XOR de 42 bits no son por sí mismos la contraseña en texto o flujo de bytes.
"""

for path in [
    r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\EL_GRAN_LIBRO_DE_FALLOS_GSMG.md',
    r'c:\PROYECTOS\jahm1997\curva eliptica\EL_GRAN_LIBRO_DE_FALLOS_GSMG.md'
]:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(sec_libro)
    print(f'Actualizado {path}')

# Actualizar solution_race.md
with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\formulas\solution_race.md', 'r', encoding='utf-8') as f:
    sr_txt = f.read()

sr_secs = re.findall(r'##\s*(\d+)\.', sr_txt)
next_sr = int(sr_secs[-1]) + 1 if sr_secs else 50

sec_race = f"""

## {next_sr}. Geometría Dual del Triángulo Génesis 14x14 (Experimento 156)

### {next_sr}.1 Planteamiento y Evidencia
- Se evaluaron las proyecciones del triángulo dual de Génesis: los 91 bits inferiores ($r > c$), los 13 caracteres de 7-bit ASCII ($13 \\times 7 = 91$), la antisimetría XOR de 42 bits y las subcadenas de `dbbi`.
- **Script:** [`experimento_156_triangulo_dual_genesis_91.py`](../experimento_156_triangulo_dual_genesis_91.py).
- **Operaciones AES:** **1,504 operaciones AES-256-CBC**.
- **Resultado:** 0 hits legibles.
- **Teorema:** Se descarta la derivación directa del bitstream inferior como contraseña del oráculo.
"""

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\formulas\solution_race.md', 'a', encoding='utf-8') as f:
    f.write(sec_race)
print('Actualizado solution_race.md')

# Actualizar PANORAMA_MAESTRO_DEFINITIVO_GSMG.md
p_pan = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
with open(p_pan, 'r', encoding='utf-8') as f:
    pan_txt = f.read()

pan_secs = re.findall(r'##\s*(\d+)\.', pan_txt)
next_pan = int(pan_secs[-1]) + 1 if pan_secs else 37

sec_pan = f"""

---

## {next_pan}. Experimento 156: Geometría Dual del Triángulo Génesis 14x14 (T13 = 91)

- **Objetivo:** Auditar si los 91 bits duales del triángulo inferior ($r > c$), la decodificación en 13 caracteres de 7-bit ASCII, o la antisimetría de 42 unos abren `salph_inner` o `cosmic`.
- **Métricas:** 109 candidatos directos + 425 combinaciones cósmicas -> **1,504 operaciones AES**.
- **Descubrimiento Matemático:** La matriz $14 \\times 14$ de Génesis tiene una antisimetría $M[r, c] \\oplus M[c, r]$ de exactamente **42 unos**, y su partición $91 = 13 \\times 7$ genera 13 caracteres ASCII de 7 bits.
- **Resultado:** 0 hits legibles.
- **Teorema:** La estructura dual confirma el diseño armónico del tablero, pero no opera como contraseña plana directa.
"""

with open(p_pan, 'a', encoding='utf-8') as f:
    f.write(sec_pan)
print('Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md')

