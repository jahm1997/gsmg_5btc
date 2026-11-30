nueva_seccion = """
## 105. Experimento 140: Análisis Criptoanalítico de Sustitución Monoalfabética sobre los 84 Tokens de dbbi

### 140.1 Fundamento
Tras la compresión de `dbbi` mediante los straddles (1, 4) en 84 tokens gobernados por 11 símbolos únicos (alfabeto compacto A..K):
- El símbolo más frecuente (`A` = token `'2'`) ocurre 20 veces (23.8%), coincidiendo con la frecuencia empírica del espacio `' '` o de la letra `'E'` en textos cifrados en inglés.
- El segundo símbolo más frecuente (`B` = token `'5'`) ocurre 18 veces (21.4%).
- Se analizó la segmentación léxica de las 21 palabras resultantes si `A` actúa como espacio, identificando palabras unigramas (`I`, `A`), palabras con geminación final (`EFF` $\\to$ `ALL`, `SEE`, `TOO`), patrones alternados (`BDDBDB`) y trigeminaciones (`CFFFD`).
- Se evaluaron configuraciones de sustitución coherentes con frecuencias estándar del inglés y raíces semánticas.

### 140.2 Ejecución y Resultados
- **Script:** [`experimento_140_sustitucion_monolexica_dbbi.py`](experimento_140_sustitucion_monolexica_dbbi.py).
- **Candidatos evaluados:** 18 variantes con texto plano con espacios, sin espacios, strip y hashes `sha256`.
- **Operaciones AES:** 108 pruebas de descifrado sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

