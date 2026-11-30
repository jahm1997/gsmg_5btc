nueva_seccion = """
## 104. Experimento 139: Intersección de la Diagonal del Conejo (8k+7) sobre dbbi

### 139.1 Fundamento Matemático
De las 24 celdas coloreadas de la silueta del conejo en la Espiral de Ulam de Génesis (índices $8k+7$, residuo 7 mod 8):
- **Exactamente 11 celdas** caen dentro del dominio $1..91$ de `dbbi`:  
  $$k \\in \\{0 \\dots 10\\} \\implies \\{7, 15, 23, 31, 39, 47, 55, 63, 71, 79, 87\\}$$
- Letras correspondientes: `b i h b e f d b c b e`.
- Dígitos asociados: `[2, 9, 8, 2, 5, 6, 4, 2, 3, 2, 5]`.
- Suma de dígitos: **48** (coincidencia con los 48 bytes necesarios para clave AES-256 + IV de OpenSSL).
- Máscara de primalidad: `10011001111` (estructura análoga a la máscara de colores `10001110111` de Génesis).

### 139.2 Ejecución y Resultados
- **Script:** [`experimento_139_conejo_diagonal_dbbi.py`](experimento_139_conejo_diagonal_dbbi.py).
- **Candidatos evaluados:** 32 variantes con texto, dígitos, máscaras y combinaciones con `enter` y `thispassword`.
- **Operaciones AES:** 192 pruebas sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

