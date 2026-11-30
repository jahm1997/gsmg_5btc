import re

sec_libro = """

## 157. Experimento 157: Hipótesis de 'Close Friends' (Números Amigos, Primos Gemelos y Lengua Holandesa)

### 157.1 Planteamiento e Hipótesis
Auditoría exhaustiva de la directriz del Creador:
> *"My close friends have the best chance of solving it (a few tried). But they don't have the skills some of you do. NOTE: that is a hint."*
y su convergencia con la instrucción del Arquitecto:
> *"reinserting the prime basics"*

Se exploraron cuatro familias matemáticas y lingüísticas completamente inéditas en el catálogo histórico:
1. **Números Amigos (Amicable Numbers):** Pares $(a, b)$ con suma de divisores propios mutua ($(220, 284)$, $(1184, 1210)$, $(2620, 2924)$, etc.), sus sumas y productos.
2. **Primos Gemelos (Twin Primes / Close Primes):** Pares de primos con diferencia 2 hasta 200 ($(3, 5), \\dots, (191, 193)$) y su intersección con los 11 primos de Ulam ($7, 31, 71, 103, 151, 191$).
3. **Primos Primos (Cousin Primes, diff 4) y Primos Sexys (diff 6).**
4. **Semántica en Neerlandés y Nombres Fundacionales:** Expresiones en lengua materna de Jrk Bgrt (`vrienden`, `goede vrienden`, `hechte vrienden`, `amicale getallen`, `tweelingpriemen`) y referencias GSMG (`lucy`, `hal`, `half and better half`).

### 157.2 Ejecución y Resultados
- **Script:** [`experimento_157_close_friends_amicable_twin_primes.py`](experimento_157_close_friends_amicable_twin_primes.py).
- **Candidatos evaluados:** 1,259 passphrases únicas (literales, combinaciones y hashes sha256).
- **Operaciones AES:** **7,554 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `ct_cosmic` (KDFs `sha256` y `md5`).
- **Resultado:** 0 hits legibles.

### 157.3 Conclusión y Teorema
La frase *"my close friends have the best chance of solving it"* no alude directamente a las definiciones numéricas formales de números amigos ni primos gemelos como cadenas de texto plano o contraseñas numéricas.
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
next_sr = int(sr_secs[-1]) + 1 if sr_secs else 51

sec_race = f"""

## {next_sr}. Hipótesis 'Close Friends': Números Amigos y Primos Gemelos (Experimento 157)

### {next_sr}.1 Planteamiento y Evidencia
- Se auditó la hipótesis teórica de números sobre la pista *"close friends"* y *"prime basics"*: 1,259 candidatos entre números amigos ($(220, 284)$, etc.), primos gemelos, primos sexys y holandés.
- **Script:** [`experimento_157_close_friends_amicable_twin_primes.py`](../experimento_157_close_friends_amicable_twin_primes.py).
- **Operaciones AES:** **7,554 operaciones AES-256-CBC**.
- **Resultado:** 0 hits legibles.
- **Teorema:** Se descarta el mapeo directo de números amigos y primos gemelos como contraseñas textuales.
"""

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\formulas\solution_race.md', 'a', encoding='utf-8') as f:
    f.write(sec_race)
print('Actualizado solution_race.md')

# Actualizar PANORAMA_MAESTRO_DEFINITIVO_GSMG.md
p_pan = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
with open(p_pan, 'r', encoding='utf-8') as f:
    pan_txt = f.read()

pan_secs = re.findall(r'##\s*(\d+)\.', pan_txt)
next_pan = int(pan_secs[-1]) + 1 if pan_secs else 38

sec_pan = f"""

---

## {next_pan}. Experimento 157: Hipótesis de 'Close Friends' (Números Amigos y Primos Gemelos)

- **Objetivo:** Auditar si la pista del creador (*"close friends"*) y del Arquitecto (*"prime basics"*) refiere a números amigos o primos gemelos.
- **Métricas:** 1,259 candidatos x 2 KDFs x 3 oráculos -> **7,554 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** Se descarta el uso directo de pares de números amigos y primos gemelos como contraseña plana de `salph_inner`.
"""

with open(p_pan, 'a', encoding='utf-8') as f:
    f.write(sec_pan)
print('Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md')

