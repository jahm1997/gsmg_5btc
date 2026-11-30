nueva_sec39 = """
## 39. Operación Criptográfica Profunda 'shabef our first hint is your last command' + anstoo (Experimento 145)

### 39.1 Planteamiento y Evidencia
Auditoría sistemática de la directriz envolvente de `salph_inner` mediante operaciones a nivel de byte:
- XOR directo de 32 bytes entre los hashes de First Hint (`5ac40783...`) y Last Command (`250f3772...`, `HASHTHETEXT`, `89727c59...`).
- Fusión triple XOR con las respuestas previas (anstoo: 18 letras de `dbbi`, 765, `matrixsumlist`, 86, 64, 104, 127).
- **Script:** [`experimento_145_firsthint_lastcmd_xor_anstoo.py`](../experimento_145_firsthint_lastcmd_xor_anstoo.py).
- **Operaciones AES:** 43,008 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec39)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec26 = """

---

## 26. Experimento 145: Operación Criptográfica Profunda 'shabef our first hint is your last command' + anstoo

- **Objetivo:** Auditar si la operación XOR y concatenación de 32 bytes entre First Hint y Last Command genera la clave de `salph_inner`.
- **Métricas:** 7,168 variantes $\times$ 6 KDFs $\to$ **43,008 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** La directriz `our first hint is your last command` no es un operador XOR ciego sobre hashes de fases previas.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec26)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

