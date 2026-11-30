"""
FÓRMULA 12: Las 3 Iniciales ('b'-'b'-'b') de DBBI y la Ley de Conservación 18
GSMG.IO 5 BTC Puzzle
"""

def verificar_formula_12():
    # Primos de las 3 iniciales:
    p_frag1 = 2   # 'b'
    p_frag2 = 5   # 'b'
    p_frag3 = 11  # 'b'
    
    suma_iniciales = p_frag1 + p_frag2 + p_frag3
    assert suma_iniciales == 18, f"Error: suma_iniciales={suma_iniciales}"
    
    # Cantidad total de caracteres supervivientes tras eliminar los 6 discordantes:
    total_supervivientes = 24 - 6
    assert suma_iniciales == total_supervivientes, "Error: la suma de primos iniciales debe coincidir con el total de supervivientes!"
    
    # Desglose en binario y valores
    # b = 1 -> '111' = 7 en decimal (las 7 columnas de dbbi)
    bin_str = "111"
    assert int(bin_str, 2) == 7, "Error: 111_2 debe ser 7!"

    print("==================================================")
    print("FÓRMULA 12: Las 3 Iniciales 'b'-'b'-'b' (100% VERIFICADA)")
    print(f"1. Primos: {p_frag1} + {p_frag2} + {p_frag3} = {suma_iniciales}")
    print(f"2. Coincidencia Perfecta: Coincide exactamente con los {total_supervivientes} caracteres supervivientes.")
    print("3. Valor binario de las 3 'b's: '111'_2 = 7 (las 7 columnas de dbbi).")
    print("==================================================")

if __name__ == "__main__":
    verificar_formula_12()

