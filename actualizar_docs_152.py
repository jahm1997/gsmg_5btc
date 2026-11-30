nueva_sec46 = """
## 46. El Bloque de 6 Letras de #FEFEFE en faed y el Ancla 64 (Experimento 152)

### 46.1 Planteamiento y Evidencia
Exploración de la partición de `faed` en 95 bloques de 6 letras ($95 \\times 6 = 570$):
- Bloque #24 (celda #64 Col-major): `egdebh` (`574528`).
- Bloque #52 (celda #104 Row-major): `iicecb` (`993532`).
- Bloques en espirales Fase 0 (`eieeec`) y Ulam (`eifgbf`).
- Cruces con 64, 104, `#FEFEFE`, `enter` y `thispassword`.
- **Script:** [`experimento_152_fefefe_bloque6_faed.py`](../experimento_152_fefefe_bloque6_faed.py).
- **Operaciones AES:** 1,224 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec46)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec33 = """

---

## 33. Experimento 152: El Bloque de 6 Letras de #FEFEFE en faed y el Ancla 64

- **Objetivo:** Auditar si los bloques de 6 letras asignados a la celda `#FEFEFE` en `faed` (`egdebh` y `iicecb`) abren `salph_inner`.
- **Métricas:** 204 variantes evaluadas $\to$ **1,224 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** Los bloques de 6 letras de `#FEFEFE` forman la signatura de la celda pero no son la clave directa del contenedor.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec33)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

