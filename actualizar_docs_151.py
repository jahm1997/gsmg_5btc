nueva_sec45 = """
## 45. Las 7 Contraseñas Entrelazadas y los 7 Filamentos de dbbi (Experimento 151)

### 45.1 Planteamiento y Evidencia
Exploración de la directriz de las "7 intertwined passwords" mediante:
- 7 filamentos de 13 caracteres de `dbbi` (`dbbi[i::7]`, valores binarios de primos: `[437, 6511, 6941, 4057, 8126, 3865, 7999]`).
- Fusión XOR de los 7 hashes canónicos de las fases 0, 1, 2, 2.5, 3.2 y SalPhaseIon.
- **Script:** [`experimento_151_seven_intertwined_passwords.py`](../experimento_151_seven_intertwined_passwords.py).
- **Operaciones AES:** 222 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec45)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec32 = """

---

## 32. Experimento 151: Las 7 Contraseñas Entrelazadas y los 7 Filamentos de dbbi

- **Objetivo:** Auditar la directriz del Arquitecto de las "7 intertwined passwords" cruzando los 7 filamentos de `dbbi` ($7 \\times 13$) y la fusión XOR de las 7 contraseñas canónicas del puzzle.
- **Métricas:** 37 variantes evaluadas $\to$ **222 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** El entrelazamiento de las 7 contraseñas históricas o los 7 filamentos de `dbbi` no constituye directamente la clave AES.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec32)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

