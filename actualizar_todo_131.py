import os

text_exp131 = """

## 97. Experimento 131: Ensamblaje 'shabef' (SHA-256 Before) sobre `salph_inner`

### 131.1 Marco Teórico y Patrón Maestro de OpenSSL
Se analizó la sintaxis exacta de comando utilizada con éxito en todas las fases anteriores del puzzle:
- Fase 2: `-pass pass:eb3efb51...` = `hex(sha256("causality"))`
- Fase 3: `-pass pass:1a57c572...` = `hex(sha256(7_partes_concatenadas))`
- Fase 3.2: `-pass pass:250f3772...` = `hex(sha256("jacquefresco...principle"))`
- Decentraland: `hex(sha256("GSMGIO5BTC..."))`
**Regla de Oro Invariable:** El autor **NUNCA** pasa cadenas en texto plano a `-pass pass:`; siempre pasa el hash en formato **string hexadecimal de 64 caracteres en minúsculas**.
Por ende, el término `shabef` (SHA Before) que precede a `salph_inner` indica la pre-computación de `sha256(preimagen).hexdigest()`.

### 131.2 Espacio de Preimágenes Evaluado
Se generaron 1,671 preimágenes combinando:
1. Piezas atómicas de SalPhaseIon: `matrixsumlist`, `ciaobellao`, `thispassword`, `enter`.
2. Candidatos de `yellowblueprimes` (YBP-1 a YBP-6).
3. Directrices canónicas de `faed` (`POINT TO YIN`, `KNOW HINT`, `NOTE B`, `FOR HERE EVEN SOVIET`, `bbaebhhffcci`).
4. Extremos del candado: `our first hint is your last command`, `5ac40783...`, `89727c59...`, `theflowerblossoms...`, `anstoo`.
5. Triples y pares canónicos con separadores `""`, `" "`, `"\n"`, `":"`.

### 131.3 Ejecución y Resultados
- **Script:** [`experimento_131_shabef_ensamblaje_salphaseion.py`](experimento_131_shabef_ensamblaje_salphaseion.py).
- **Contraseñas generadas:** 6,682 claves (bajo `hex(sha256)`, raw bytes, y texto plano).
- **Operaciones AES ejecutadas:** **26,728 pruebas** sobre `salph_inner` y `p32_trailing` bajo KDFs OpenSSL `sha256` y `md5`.
- **Resultado:** **0 hits legibles (ratio $\ge 0.65$).**
- **Conclusión de Rigor Criptográfico:** A pesar de replicar con exactitud el patrón formal de `-pass pass:hex(sha256(preimage))` de las Fases 2, 3 y 3.2, las concatenaciones estándar de las etiquetas visibles de SalPhaseIon no abren `salph_inner`. El pre-requisito radica en la decodificación matemática subyacente de los bloques crudos `faed` y `dbbi`.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    if os.path.exists(path):
        with open(path, 'a', encoding='utf-8') as f:
            f.write(text_exp131)
        print("Registrado en:", path)

# Actualizar formulas/solution_race.md
with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write("""

## 29. Ensamblaje Riguroso 'shabef' (hex(sha256(preimage))) sobre salph_inner (Experimento 131)

### 29.1 Fundamento
Auditoría sistemática del patrón comprobado de OpenSSL de las fases resueltas (2, 3, 3.2), donde el argumento de descifrado es invariablemente `hex(sha256(preimagen))`.
- **Script:** [`experimento_131_shabef_ensamblaje_salphaseion.py`](../experimento_131_shabef_ensamblaje_salphaseion.py).
- **Espacio:** 1,671 preimágenes atómicas, pares y triples de SalPhaseIon $\\to$ 6,682 claves AES evaluadas.
- **Operaciones Ejecutadas:** **26,728 operaciones AES** bajo KDFs `sha256` y `md5`.
- **Resultado:** 0 hits legibles.
- **Conclusión:** Se ratifica que las etiquetas visibles no constituyen la preimagen directa; la preimagen proviene de la operación criptográfica sobre `dbbi` y `faed`.
""")
print("solution_race.md actualizado.")

# Actualizar PANORAMA_MAESTRO_DEFINITIVO_GSMG.md
path_pan = 'C:\Users\jahm1997/.gemini/antigravity/brain/357acab8-20e9-4477-80d1-fd5a000ec0fd/PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
with open(path_pan, 'a', encoding='utf-8') as f:
    f.write("""

---

## 16. Experimento 131: Ensamblaje 'shabef' bajo el Estándar hex(sha256(preimagen))

- **Objetivo:** Aplicar la sintaxis canónica de las Fases 2, 3 y 3.2 (`-pass pass:hex(sha256(preimage))`) sobre todas las combinaciones de SalPhaseIon.
- **Métricas:** 1,671 preimágenes $\\times$ formas canónicas $\\to$ **26,728 operaciones AES** sobre `salph_inner` y `p32_trailing`.
- **Resultado:** 0 hits legibles.
- **Conclusión:** La preimagen exacta no es una simple yuxtaposición de etiquetas de texto; está ligada a la resolución interna de `faed` y `dbbi`.
""")
print("PANORAMA_MAESTRO_DEFINITIVO_GSMG.md actualizado.")

