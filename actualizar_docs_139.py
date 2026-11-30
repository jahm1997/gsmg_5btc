nueva_sec33 = """
## 33. Intersección de la Diagonal del Conejo (8k+7) sobre dbbi (Experimento 139)

### 33.1 Planteamiento y Evidencia
De las 24 celdas del conejo en la Espiral de Ulam de Génesis ($8k+7$):
- **Exactamente 11 celdas** caen dentro del dominio $1..91$ de `dbbi`: $\\{7, 15, 23, 31, 39, 47, 55, 63, 71, 79, 87\\}$.
- Extraen las 11 letras: `bihbefdbcbe` (dígitos `29825642325`, suma exactísima de **48**, la longitud total de Key 32B + IV 16B en OpenSSL).
- Máscara de primos: `10011001111`.
- **Script:** [`experimento_139_conejo_diagonal_dbbi.py`](../experimento_139_conejo_diagonal_dbbi.py).
- **Operaciones AES:** 192 pruebas de descifrado.
- **Resultado:** 0 hits legibles.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec33)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec20 = """

---

## 20. Experimento 139: Intersección de la Diagonal del Conejo (8k+7) sobre dbbi

- **Objetivo:** Auditar si las celdas de la Espiral de Ulam del conejo que caen dentro de `dbbi` forman la clave.
- **Métricas:** 11 celdas extraen `bihbefdbcbe` (suma 48, tamaño Key+IV) $\to$ 32 candidatos $\times$ 6 KDFs $\to$ **192 operaciones AES**.
- **Resultado:** 0 hits legibles.
- **Teorema:** El mapeo del conejo selecciona un subconjunto geométrico clave, pero requiere la fase de decodificación o sustitución completa.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec20)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

