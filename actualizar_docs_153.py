import re

sec_libro = """

## 153. Experimento 153: Sintaxis y Ensamble de 'thispassword' + 'our first hint is your last command' + 'enter' + 'anstoo'

### 153.1 Planteamiento e Hipótesis
Auditoría exhaustiva de la sintaxis composicional de las directrices que flanquean a `salph_inner` en la sopa de SalPhaseIon:
- `thispassword` (`cfob...` en base-16 ASCII)
- `shabef our first hint is your last command`
- `enter` (`abba...` binario de 40 bits)
- `shabef anstoo`
Se formularon todas las interpretaciones gramaticales:
1. First Hint: `theseedisplanted`, `theflowerblossomsthroughwhatseemstobeaconcretesurface`, `Roses are White but often Red...`, `HASHTHETEXT`, `GSMGIO5BTCPUZZLECHALLENGE...`, `our first hint is your last command`.
2. Last Command: `89727c59...`, `SHA256(...)`, `openssl enc -aes-256-cbc`, `ciaobellao`, `theone`, `THEMATRIXHASYOU`, `giveitjustonesecond`.
3. Intercalación con separadores literales (`""`, `" "`, `"\\n"`, `":"`, `"_"`, `"-"`, `"/"`, `"+"`), prefijo `thispassword`, sufijo `enter` y doble hash `shabef anstoo` (`sha256(sha256(...))`).

### 153.2 Ejecución y Resultados
- **Script:** [`experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py`](experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py).
- **Candidatos evaluados:** 41,474 passphrases únicas.
- **Operaciones AES:** **248,844 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic` (KDFs `sha256` y `md5`).
- **Resultado:** 0 hits legibles.

### 153.3 Conclusión y Teorema
Las etiquetas gramaticales de la sopa (`thispassword`, `enter`, `shabef anstoo`) actúan exclusivamente como metadatos explicativos del flujo arquitectónico y no como material directo de contraseña mediante concatenación sintáctica con comandos o URLs históricas.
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
next_sr = int(sr_secs[-1]) + 1 if sr_secs else 47

sec_race = f"""

## {next_sr}. Sintaxis y Ensamble de Directrices de la Sopa (Experimento 153)

### {next_sr}.1 Planteamiento y Evidencia
- Batería de 41,474 combinaciones sintácticas estructuradas sobre las directrices de `salph_inner`:
  - `thispassword` + `First Hint` + `Last Command` + `enter` + `anstoo`.
  - Pruebas sistemáticas con separadores multilínea (`\\n`), espacios, dos puntos y hashing simple/doble.
- **Script:** [`experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py`](../experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py).
- **Operaciones AES:** **248,844 operaciones AES-256-CBC**.
- **Resultado:** 0 hits legibles.
"""

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\formulas\solution_race.md', 'a', encoding='utf-8') as f:
    f.write(sec_race)
print('Actualizado solution_race.md')

# Actualizar PANORAMA_MAESTRO_DEFINITIVO_GSMG.md
p_pan = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
with open(p_pan, 'r', encoding='utf-8') as f:
    pan_txt = f.read()

pan_secs = re.findall(r'##\s*(\d+)\.', pan_txt)
next_pan = int(pan_secs[-1]) + 1 if pan_secs else 34

sec_pan = f"""

---

## {next_pan}. Experimento 153: Sintaxis y Ensamble de 'thispassword' + 'our first hint is your last command' + 'enter' + 'anstoo'

- **Objetivo:** Auditar si la sintaxis directa de las etiquetas de la sopa enlazadas con los comandos y pistas canónicas abre `salph_inner` o `cosmic`.
- **Métricas:** 41,474 candidatos únicos $\\times$ 2 KDFs $\\times$ 3 oráculos $\\to$ **248,844 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** Las etiquetas `thispassword` y `enter` son señalizadores semánticos; no componen directamente la clave por concatenación trivial con la historia previa.
"""

with open(p_pan, 'a', encoding='utf-8') as f:
    f.write(sec_pan)
print('Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md')

