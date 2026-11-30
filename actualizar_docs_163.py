import os

exp_text = """
### Experimento 163: Asalto Quirúrgico sobre `salph_inner` mediante la Síntaxis Literal de la Envoltura Oficial (`shabef our first hint is your last command` ... `shabef anstoo`)

- **Fecha:** 2026-11-11
- **Hipótesis del Investigador:** Evaluación rigurosa de la Ruta 1 para abrir `salph_inner` (y `p32_trailing`): probar si la clave se construye ensamblando la primera pista oficial (`our first hint` = `479484` / `Yellow has a number and so does blue` / `theseedisplanted`), el comando que abrió SalPhaseIon (`your last command` = `89727c59...` / `HASHTHETEXT`), el separador `enter` (`\\n`, `\\r\\n`), y la respuesta de fase previa (`anstoo` = `ciaobellao` / `INCASEYOUMANAGETOCRACKTHIS...` / `halfandbetterhalf`), aplicando la directriz `shabef` (hashear con SHA-256 antes de concatenar).
- **Espacio de Búsqueda:**
  1. `our first hint`: 13 variantes (los números 479/484, líneas del poema 2020, `theseedisplanted`, lírica de Fase 1).
  2. `your last command`: 4 variantes (`89727c59...`, `HASHTHETEXT`, texto completo de la imagen Génesis).
  3. `enter`: 6 variantes (`\\n`, `\\r\\n`, espacio, `_`, `enter`, vacío).
  4. `anstoo`: 9 variantes (`ciaobellao`, `theone`, texto plano del VIC de 3.2, `halfandbetterhalf`, `causality`, vacío).
  5. Operador `shabef`: aplicado como `sha256(hint1) + last_command`, `sha256(hint1) + sha256(last_cmd)`, `hint1 + sha256(last_cmd)`, con y sin `sha256(ans)`.
  6. Modos de clave: texto crudo, `hex(sha256(pw))` en minúsculas y mayúsculas.
  - Total de contraseñas crudas generadas: 14,820.
  - Total de claves y hashes evaluados: 44,460.
- **KDFs Probados:** OpenSSL EVP_BytesToKey con SHA-256 (`-md sha256`) y con MD5 (`-md md5`).
- **Oráculos Evaluados:**
  1. `salph_inner` (Salt `3ab585348552415d`, 80B CT).
  2. `p32_trailing` (Salt `b45a5e3d827593ca`, 80B CT).
- **Operaciones Ejecutadas:** 44,460 claves $\\times$ 2 KDFs $\\times$ 2 oráculos = **177,840 operaciones AES-256-CBC**.
- **Resultado:** **0 hits legibles.**
- **Conclusión y Teorema Deductivo:**
  1. Las frases envolventes `shabef our first hint is your last command` y `shabef anstoo` actúan como **metadatos de descripción procedimental**, no como una plantilla de unión sintáctica de strings.
  2. Queda refutada la apertura de `salph_inner` por concatenación ingenua de los nombres de las pistas, demostrando que la llave requiere el procesamiento de los bloques internos de SalPhaseIon.
"""

# 1. Update local EL_GRAN_LIBRO_DE_FALLOS_GSMG.md
p1 = "puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"
if os.path.exists(p1):
    with open(p1, "a", encoding="utf-8") as f:
        f.write(exp_text)
    print("Actualizado:", p1)

# 2. Update root EL_GRAN_LIBRO_DE_FALLOS_GSMG.md
p2 = "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"
if os.path.exists(p2):
    with open(p2, "a", encoding="utf-8") as f:
        f.write(exp_text)
    print("Actualizado:", p2)

# 3. Update solution_race.md
race_entry = """
### Sección 58: Experimento 163 — Asalto a `salph_inner` vía Sintaxis `shabef ... anstoo`
- **Fecha:** 2026-11-11
- **Evaluación:** 44,460 claves/hashes probados sobre `salph_inner` y `p32_trailing` (**177,840 operaciones AES-256-CBC**).
- **Resultado:** 0 hits. Se descarta la concatenación sintáctica directa de las etiquetas de envoltura; la clave de `salph_inner` proviene de una operación sobre los bloques de datos.
"""
p3 = "puzzles/gsmg_5btc/formulas/solution_race.md"
if os.path.exists(p3):
    with open(p3, "a", encoding="utf-8") as f:
        f.write(race_entry)
    print("Actualizado:", p3)

# 4. Update PANORAMA_MAESTRO_DEFINITIVO_GSMG.md
panorama_path = r"C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md"
pano_entry = """
### Sección 45: Experimento 163 — Evaluación de la Envoltura `shabef ... anstoo` sobre `salph_inner`
- **Fecha:** 2026-11-11
- **Resumen:** 177,840 operaciones AES descartaron el ensamble de cadenas literales de `our first hint` y `your last command`. Refuerza la necesidad de operar los bloques de datos numéricos.
"""
if os.path.exists(panorama_path):
    with open(panorama_path, "a", encoding="utf-8") as f:
        f.write(pano_entry)
    print("Actualizado:", panorama_path)

