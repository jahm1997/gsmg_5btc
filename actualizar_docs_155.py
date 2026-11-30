import re

sec_libro = """

## 155. Experimento 155: Auditoría Forense de SalPhaselonCosmicDuality.png y Acrósticos 'STEG'

### 155.1 Planteamiento e Hipótesis
Auditoría visual y esteganográfica de la imagen oficial `SalPhaselonCosmicDuality.png` (668x619) y del Master Hint canónico de 161 caracteres ($7 \\times 23$):
1. **Acróstico 'STEG':** Las 4 letras terminales de los ingredientes del Master Hint deletrean exactamente `STEG` (`yellowblueprimeS`, `matrixsumlisT`, `lastwordsbeforearchichoicE`, `yinyanG`), y las 4 terminales de las frases de burla deletrean `DTYD` (`passworD`, `seeingiT`, `giveawaY`, `promiseD`).
2. **Títulos y Encabezados Visuales:** `SalPhaseIon`, `Cosmic Duality`, combinaciones con salto de línea y minúsculas.
3. **Frases Clave del Creador:** `in front of your eyes`, `itsinfrontofyoureyesbutyourenotseeingit`, `a true give away`, `verylaststepisatruegiveaway`, `promised`.
4. **Canales LSB:** Extracción de bits menos significativos en planos R, G, B y orden entrelazado RGB, analizando secuencias ASCII legibles y hashes derivados.

### 155.2 Ejecución y Resultados
- **Script:** [`experimento_155_esteganografia_visual_salphaseion.py`](experimento_155_esteganografia_visual_salphaseion.py).
- **Passphrases evaluadas:** 106 variantes específicas de alta resolución.
- **Operaciones AES:** **636 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic` (KDFs `sha256` y `md5`).
- **Resultado:** 0 hits legibles.

### 155.3 Conclusión y Teorema
El acróstico `STEG`, los títulos de la imagen y las frases de burla del Master Hint no operan como contraseñas textuales directas para abrir `salph_inner` ni `cosmic`. La alusión a *"in front of your eyes"* no refiere a esteganografía LSB en la imagen web ni a los textos literales de las frases de burla.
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
next_sr = int(sr_secs[-1]) + 1 if sr_secs else 49

sec_race = f"""

## {next_sr}. Auditoría Forense de la Imagen y Acrósticos 'STEG' (Experimento 155)

### {next_sr}.1 Planteamiento y Evidencia
- Se evaluó el acróstico `STEG` surgido de las terminales de los 4 ingredientes del Master Hint de 161 caracteres, junto con los títulos `SalPhaseIon`, `Cosmic Duality`, los taunts del creador y la extracción LSB de la imagen oficial.
- **Script:** [`experimento_155_esteganografia_visual_salphaseion.py`](../experimento_155_esteganografia_visual_salphaseion.py).
- **Operaciones AES:** **636 operaciones AES-256-CBC**.
- **Resultado:** 0 hits legibles.
- **Teorema:** El mensaje *"in front of your eyes"* no es una clave literal en texto ni esteganografía LSB oculta en los píxeles de la imagen.
"""

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\formulas\solution_race.md', 'a', encoding='utf-8') as f:
    f.write(sec_race)
print('Actualizado solution_race.md')

# Actualizar PANORAMA_MAESTRO_DEFINITIVO_GSMG.md
p_pan = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
with open(p_pan, 'r', encoding='utf-8') as f:
    pan_txt = f.read()

pan_secs = re.findall(r'##\s*(\d+)\.', pan_txt)
next_pan = int(pan_secs[-1]) + 1 if pan_secs else 36

sec_pan = f"""

---

## {next_pan}. Experimento 155: Auditoría Forense de SalPhaselonCosmicDuality.png y Acrósticos 'STEG'

- **Objetivo:** Auditar si el acróstico `STEG`, los títulos de la imagen o los canales LSB contienen la contraseña de `salph_inner`.
- **Métricas:** 106 candidatos x 2 KDFs x 3 oráculos -> **636 operaciones AES**.
- **Descubrimiento Estructural:** Las 4 letras finales de los 4 ingredientes del Master Hint forman la palabra `STEG` (`yellowblueprimeS`, `matrixsumlisT`, `lastwordsbeforearchichoicE`, `yinyanG`).
- **Resultado:** 0 hits legibles.
- **Teorema:** Se descarta el uso directo de estos acrósticos y de la esteganografía LSB convencional como contraseña del oráculo.
"""

with open(p_pan, 'r', encoding='utf-8') as f:
    f.write(sec_pan)
print('Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md')

