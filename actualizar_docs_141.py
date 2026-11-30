nueva_sec35 = """
## 35. Inyección Directa de Clave (32B) e IV (16B) Crudos (48 Bytes Directos) sin KDF (Experimento 141)

### 35.1 Planteamiento
Evaluación de la hipótesis de bypass de KDF mediante `-K <hex64>` y `-iv <hex32>` (48 bytes totales), motivada por la suma de las 11 celdas del conejo en `dbbi` ($\sum = 48$):
- Derivaciones directas de `dbbi`, `bihbefdbcbe`, secuencias de 13 bytes repetidas a 48B, y sal duplicada como IV.
- **Script:** [`experimento_141_raw_key_iv_48bytes_dbbi.py`](../experimento_141_raw_key_iv_48bytes_dbbi.py).
- **Operaciones AES:** 102 pruebas directas.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec35)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec22 = """

---

## 22. Experimento 141: Inyección Directa de Clave (32B) e IV (16B) Crudos (48 Bytes Directos) sin KDF

- **Objetivo:** Probar el bypass de KDF con pares de Key (32B) e IV (16B) crudos basados en la suma 48 de las 11 celdas del conejo y secuencias de `dbbi`.
- **Métricas:** 17 configuraciones $\times$ 2 modalidades de IV $\to$ **102 operaciones AES directas**.
- **Resultado:** 0 hits legibles.
- **Teorema:** El contenedor `salph_inner` requiere una contraseña que pasa por la función KDF (`EVP_BytesToKey`) y no una inyección cruda de clave/IV arbitraria.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec22)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

