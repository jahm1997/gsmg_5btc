sec24_text = """
---

## 24. Evaluación de la Anatomía del Conejo y el Ancla #FEFEFE (Experimento 126)

### 24.1 Parámetros Dimensionales del Conejo
Se evaluaron exhaustivamente las coordenadas cartesianas y las proyecciones lineales de la celda `#FEFEFE`:
- Ubicación: (7, 4) en 0-indexed / (8, 5) en 1-indexed.
- Proyección col-major: índice **64**, biyectivo con los 64 bytes de texto plano de `salph_inner`.
- Ojo del conejo en (7, 6): índice row-major **104**, alineado con `matrixsumlist` y ToE.
- Resta anatómica: $104 - 64 = \mathbf{40}$, exactamente los 40 bits de `abba2` (`enter`).
- En la espiral Génesis: paso 163, donde se invierte el bit 3 de la letra `'n'` de `"gsmg.io/theseedisplanted"`.

### 24.2 Ejecución y Resultados
Con `experimento_126_conejo_fefefe_anatomia_salph.py`, se evaluaron **21,440 operaciones AES** sobre `salph_inner` y `p32_trailing` probando 1,340 combinaciones de `#FEFEFE`, coordenadas, valores decimales (254, 101010, 42), la semilla con el bit alterado (`theseedisplatfed`), y cruces con `thispassword` y `enter`.
- **Resultado:** 0 hits legibles.
- **Conclusión Técnica:** La anatomía del conejo establece las dimensiones estructurales de los contenedores de datos del juego, pero sus identificadores no constituyen una contraseña en texto plano directo.
"""

with open("puzzles/gsmg_5btc/formulas/solution_race.md", "a", encoding="utf-8") as f:
    f.write(sec24_text)
print("Section 24 appended to solution_race.md")
