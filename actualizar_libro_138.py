nueva_seccion = """
## 103. Experimento 138: Teoría de Coprimalidad de Euler (phi(91) = 72) y Partición Local de dbbi

### 138.1 Fundamento Matemático
Se analizó la estructura aritmética de $91 = 7 \\times 13$:
1. **Coprimalidad Global (Función Totiente de Euler):**  
   $$\\phi(91) = (7-1)(13-1) = 6 \\times 12 = 72$$
   Existen exactamente 72 posiciones coprimas con 91 en `dbbi`, y exactamente 19 posiciones no coprimas (múltiplos de 7 y 13).  
   En los múltiplos de 7 (las 13 letras que cierran cada bloque de 7): `bbeeghhbbebge` (11 primos y solo 2 compuestos).
2. **Coprimalidad Local ($\\\\gcd(d, i) = 1$):**  
   Al evaluar el máximo común divisor entre el dígito $d \\in \\{1..9\\}$ y su posición $i \\in \\{1..91\\}$, las 91 celdas se dividen en exactamente 55 coprimas (número de Fibonacci $F_{10} = 55$) y 36 no coprimas ($6^2$).
3. Se generaron variantes en texto plano, hexadecimal, secuencias binarias de primos a bytes (9 bytes de los 72 bits coprimos) y hashes SHA-256 (`shabef`).

### 138.2 Ejecución y Resultados
- **Script:** [`experimento_138_coprimos_euler_phi91_dbbi.py`](experimento_138_coprimos_euler_phi91_dbbi.py).
- **Candidatos evaluados:** 46 secuencias derivadas de las particiones coprimas.
- **Operaciones AES:** 276 pruebas de descifrado sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

