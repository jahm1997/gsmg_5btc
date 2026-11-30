nueva_sec34 = """
## 34. Sustitución Monoalfabética y Segmentación Léxica de dbbi (Experimento 140)

### 34.1 Planteamiento
Análisis del texto compacto de 84 símbolos (11 letras A..K) de `dbbi` bajo la hipótesis de que el token `'2'` (20 apariciones, 23.8%) actúe como delimitador de espacio `' '`:
- Produce 21 palabras con patrones morfológicos definidos (unigramas, geminaciones como `EFF`, secuencias `BDDBDB`).
- **Script:** [`experimento_140_sustitucion_monolexica_dbbi.py`](../experimento_140_sustitucion_monolexica_dbbi.py).
- **Operaciones AES:** 108 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec34)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec21 = """

---

## 21. Experimento 140: Sustitución Monoalfabética y Segmentación Léxica de dbbi

- **Objetivo:** Probar si los 84 tokens de `dbbi` forman oraciones en inglés delimitadas por espacios (token `'2'`).
- **Métricas:** 18 variantes con diccionarios de frecuencias y geminaciones $\to$ **108 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** Aunque la distribución de frecuencias de los 11 tokens imita la del lenguaje natural, el contenido subyacente no es una oración en texto plano delimitada por espacios simples.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec21)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

