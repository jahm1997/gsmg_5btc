nueva_seccion = """
## 114. Experimento 149: Extracción Quirúrgica de las 12 Celdas Coloreadas del Triángulo Superior de dbbi

### 149.1 Fundamento Matemático
Dado que los 91 caracteres de `dbbi` forman el triángulo superior estricto ($r < c$) del tablero Génesis $14 \\times 14$ ($T_{13} = 91$):
- Se identificaron las **12 celdas coloreadas estrictas** que caen en $r < c$:  
  $$(0,5), (0,13), (1,2), (1,4), (1,10), (2,7), (3,4), (3,6), (4,8), (5,6), (5,10), (6,11)$$
- Letras extraídas en esas 12 celdas: `b g b h i e h e b b c g`.
- Dígitos asociados: `[2, 7, 2, 8, 9, 5, 8, 5, 2, 2, 3, 7]`.
- **Suma exacta de dígitos: 60** (coincidencia con los 60 minutos del reloj y la suma de cierres de múltiplos de 7).
- Máscara de primos: `111001011111` (9 de las 12 celdas son números primos).
- Se evaluaron secuencias directas, inversas, mod 26, cruces con `enter`, `thispassword` y el operador `shabef`.

### 149.2 Ejecución y Resultados
- **Script:** [`experimento_149_extraccion_12_celdas_triangulo.py`](experimento_149_extraccion_12_celdas_triangulo.py).
- **Candidatos evaluados:** 93 variantes de alta fidelidad geométrica.
- **Operaciones AES:** **558 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

