import re

sec_libro = """

## 159. Experimento 159: El 'Wise Man', la Línea 1616 de Bitcoin y el Factor 140 ('hundred fourty of the investment')

### 159.1 Planteamiento e Hipótesis
Auditoría semántica y de código fuente sobre el pasaje central del Arquitecto:
> *"Take this to heart that what a wise man above hinted at is worth hundred fourty of the investment... the function of the you is now to return to the source codes allowing a temporary dissemination of the code you hopefully carry reinserting the prime basics after which you will be required to select from over twenty three ciphers sixteen encryptions and or seven intertwined passwords..."*

Se evaluaron de manera estructurada:
1. **Línea 1616 de Bitcoin (`main.cpp#l1616`):** El bloque de datos brutos del bloque Génesis (`486604799`, `The Times 03/Jan/2009 Chancellor on brink of second bailout for banks`, el payload hexadecimal `0x736B6E61...` y su preimagen invertida).
2. **Los Hombres Sabios Previos:** Satoshi Nakamoto, Jacque Fresco (*The Venus Project*), Edward Norton (*Norton's Theorem*) y John McAfee (*competencia de Norton*).
3. **El Factor 'Hundred Fourty' (140):** Probado con ortografía intencional con 'u' (`hundred fourty`, análogo a `four first hint`) y estándar (`hundred forty`), literales, porcentajes y multiplicadores (`140%`, `140x`).
4. **Directrices de Proceso del Arquitecto:** `return to the source codes`, `reinserting the prime basics`, `temporary dissemination of the code`, `cataclysmic system crash`, `killing your willpower`.

### 159.2 Ejecución y Resultados
- **Script:** [`experimento_159_wiseman_sourcecodes_140.py`](experimento_159_wiseman_sourcecodes_140.py).
- **Candidatos evaluados:** 284 passphrases únicas y cruzadas.
- **Operaciones AES:** **1,704 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `ct_cosmic` (KDFs `sha256` y `md5`).
- **Resultado:** 0 hits legibles.

### 159.3 Conclusión y Teorema
Las referencias al hombre sabio, los códigos fuente de Satoshi y la expresión *"hundred fourty of the investment"* actúan como contexto narrativo de la visión de GSMG y no constituyen contraseñas directas para el oráculo `salph_inner`.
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
next_sr = int(sr_secs[-1]) + 1 if sr_secs else 53

sec_race = f"""

## {next_sr}. El 'Wise Man', Códigos Fuente de Bitcoin y Factor 140 (Experimento 159)

### {next_sr}.1 Planteamiento y Evidencia
- Se evaluó la directriz del Arquitecto *"what a wise man above hinted at is worth hundred fourty of the investment"* y *"return to the source codes"* usando la línea 1616 de Satoshi (`main.cpp`), Jacque Fresco, Norton, McAfee y el valor `hundred fourty` (140).
- **Script:** [`experimento_159_wiseman_sourcecodes_140.py`](../experimento_159_wiseman_sourcecodes_140.py).
- **Operaciones AES:** **1,704 operaciones AES-256-CBC**.
- **Resultado:** 0 hits legibles.
- **Teorema:** Se descarta la derivación textual de las citas del hombre sabio y el titular de Satoshi como contraseña del oráculo.
"""

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\formulas\solution_race.md', 'a', encoding='utf-8') as f:
    f.write(sec_race)
print('Actualizado solution_race.md')

# Actualizar PANORAMA_MAESTRO_DEFINITIVO_GSMG.md
p_pan = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
with open(p_pan, 'r', encoding='utf-8') as f:
    pan_txt = f.read()

pan_secs = re.findall(r'##\s*(\d+)\.', pan_txt)
next_pan = int(pan_secs[-1]) + 1 if pan_secs else 40

sec_pan = f"""

---

## {next_pan}. Experimento 159: El 'Wise Man', Línea 1616 de Bitcoin y Factor 140

- **Objetivo:** Auditar si la referencia al sabio (*"wise man"*), la línea 1616 del código fuente de Bitcoin o el factor *"hundred fourty"* abren `salph_inner` o `cosmic`.
- **Métricas:** 284 candidatos x 2 KDFs x 3 oráculos -> **1,704 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** Se descarta el uso directo de las citas de Satoshi, Fresco, McAfee y el valor 140 como contraseñas del oráculo.
"""

with open(p_pan, 'a', encoding='utf-8') as f:
    f.write(sec_pan)
print('Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md')

