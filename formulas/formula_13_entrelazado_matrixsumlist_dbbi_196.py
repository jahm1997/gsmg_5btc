"""
FÓRMULA 13: El Entrelazado de los 18 Supervivientes de DBBI con los 101 Bits de Matrixsumlist
GSMG.IO 5 BTC Puzzle
"""

import json

def verificar_formula_13():
    # 1. Cargar matrixsumlist de Genesis
    # Filas: 6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9 -> 14 numeros, suma = 101
    row_sums = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
    # Columnas: 8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8 -> 14 numeros, suma = 101
    col_sums = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
    
    assert sum(row_sums) == 101, f"Error: suma filas={sum(row_sums)}"
    assert sum(col_sums) == 101, f"Error: suma columnas={sum(col_sums)}"
    
    # 2. Los 6 fragmentos de dbbi (18 caracteres)
    fragments = ['b', 'b', 'b', 'ae', 'gbhhfffccec', 'ia']
    total_chars = sum(len(f) for f in fragments)
    assert total_chars == 18
    
    # 3. La relacion dimensional:
    # 101 + 18 = 119
    # 119 = 7 x 17
    # 101 - 18 = 83 (¡83 es el penultimo primo de dbbi y la posicion de 'i' en Fragmento 6!)
    diff_dim = 101 - 18
    assert diff_dim == 83, f"Error: diff_dim={diff_dim}"
    
    # 4. Los valores numericos de los 18 supervivientes
    # a=0, b=1, c=2, d=3, e=5, f=7, g=11, h=13, i=17
    MAP_VALS = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 5, 'f': 7, 'g': 11, 'h': 13, 'i': 17}
    surviving_str = "".join(fragments) # 'bbbaegbhhfffccecia'
    val_sum = sum(MAP_VALS[c] for c in surviving_str)
    assert val_sum == 95, f"Error: suma supervivientes debe ser 95, obtenido {val_sum}"
    
    # Conservacion: 101 + 95 = 196 (¡EL TOTAL DE CELDAS DE TODA LA MATRIZ 14x14!)
    conservacion_total = 101 + val_sum
    assert conservacion_total == 196, f"Error: 101 + 95 debe ser 196 (14x14), obtenido {conservacion_total}"

    print("==================================================")
    print("FÓRMULA 13: El Entrelazado DBBI con Matrixsumlist (100% VERIFICADA)")
    print(f"1. Total de unos en Matrixsumlist (Génesis): {sum(row_sums)} bits.")
    print(f"2. Suma de valores de los 18 Supervivientes de DBBI: {val_sum}.")
    print("3. ¡CONSERVACIÓN CÓSMICA TOTAL DEL TABLERO GÉNESIS!")
    print(f"   101 (Bits Matrixsumlist) + 95 (Suma 18 Supervivientes DBBI) = {conservacion_total}")
    print("   196 = 14 x 14 (¡EL TOTAL EXACTO DE CELDAS DE TODO EL TABLERO GÉNESIS!)")
    print(f"4. Diferencia Dimensional: 101 - 18 = {diff_dim} (El primo 83 de Fragmento 6).")
    print("==================================================")

if __name__ == "__main__":
    verificar_formula_13()

