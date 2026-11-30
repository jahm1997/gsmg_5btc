exp126_text = """
---

## 126. EXPERIMENTO 126: EVALUACIÓN DE LA POSICIÓN ANATÓMICA DEL CONEJO, CELDA #FEFEFE Y DERIVACIONES GEOMÉTRICAS SOBRE SALPH_INNER Y P32_TRAILING

### 126.1 Fundamento y Alcance
1. **El Ancla #FEFEFE:**
   La única celda `#FEFEFE` en la cuadrícula de Génesis ($14 \\times 14$) se sitúa en Fila 7, Columna 4 (0-indexada) / Fila 8, Columna 5 (1-indexada).
   - En orden Col-major: índice $4 \\times 14 + 7 + 1 = \\mathbf{64}$ (coincidiendo con los 64 bytes de texto plano en `salph_inner`).
   - El ojo del conejo en (7, 6): índice row-major $\\mathbf{104}$ (coincidiendo con `matrixsumlist`, $\\pi(570)=104$ y ToE).
   - Resta anatómica: $104 - 64 = \\mathbf{40}$ (los 40 bits de `enter` en `abba2`).
   - Casilla de la espiral: paso 163 (0-based) / 164 (1-based), donde se altera el bit 3 de `'n'` (ASCII 110 $\\to$ 102 = `'f'`).
2. **Evaluación:**
   Se generaron 1,340 contraseñas base cubriendo todas las representaciones directas, hexadecimales, decimales (254, 101010, 42), coordenadas cartesianas, índices dimensionales, la semilla con el bit alterado (`theseedisplatfed`, `theseedisplated`), `BIT HERE REVERSE` y combinaciones con `thispassword` y `\\n`.

### 126.2 Ejecución y Resultados
- Script: [`experimento_126_conejo_fefefe_anatomia_salph.py`](experimento_126_conejo_fefefe_anatomia_salph.py).
- Total operaciones AES evaluadas sobre los candados de 80 bytes: **21,440 descifrados** (4 modos $\\times$ 2 KDFs).
- **Resultado:** **0 hits legibles.**
- **Conclusión Técnica:**
  Las coordenadas y etiquetas literales de `#FEFEFE` y la anatomía del conejo actúan como marcadores de diseño geométrico en el tablero, no como cadenas de texto plano que abran los candados de forma directa.
"""

for p in ["puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md", "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"]:
    with open(p, "a", encoding="utf-8") as f:
        f.write(exp126_text)
    print("Appended Exp 126 to", p)

