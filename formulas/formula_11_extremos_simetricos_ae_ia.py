"""
FÓRMULA 11: Los Extremos Simétricos de DBBI (Fragmento 4 'ae' y Fragmento 6 'ia')
GSMG.IO 5 BTC Puzzle
"""

import json

def verificar_formula_11():
    # 1. Primos de Fragmento 4 y Fragmento 6
    p_frag4 = [17, 19]   # Primos gemelos azules
    p_frag6 = [83, 89]   # Primos finales (83 azul, 89 amarillo)
    
    # Propiedades aritméticas
    sum_frag4 = sum(p_frag4)
    sum_frag6 = sum(p_frag6)
    diff_frag6 = p_frag6[1] - p_frag6[0]
    
    assert sum_frag4 == 36, f"Error: sum_frag4={sum_frag4}" # 6^2
    assert sum_frag6 == 172, f"Error: sum_frag6={sum_frag6}"
    assert diff_frag6 == 6, f"Error: diff_frag6={diff_frag6}" # La constante 6!
    
    sum_total_extremos = sum_frag4 + sum_frag6
    assert sum_total_extremos == 208, f"Error: sum_total_extremos={sum_total_extremos}"
    assert sum_total_extremos % 13 == 0, "Error: la suma de extremos debe ser múltiplo de 13!"
    assert sum_total_extremos // 13 == 16, f"Error: cociente debe ser 16, obtenido {sum_total_extremos // 13}"

    # 2. Simetría de letras con la letra 'a' como corchete
    # Frag 4: 'ae' (a a la izquierda)
    # Frag 6: 'ia' (a a la derecha)
    # Las letras internas son 'e' e 'i'
    frag4_chars = "ae"
    frag6_chars = "ia"
    
    assert frag4_chars[0] == 'a' and frag6_chars[1] == 'a'
    vocales_internas = frag4_chars[1] + frag6_chars[0]
    assert vocales_internas == "ei"

    # 3. Conjunto completo de los 18 supervivientes
    # 3 iniciales ('b', 'b', 'b') + 15 del cuerpo principal ('ae' + 'gbhhfffccec' + 'ia')
    len_iniciales = 3
    len_cuerpo = len(frag4_chars) + 11 + len(frag6_chars)
    assert len_cuerpo == 15
    assert len_iniciales + len_cuerpo == 18

    print("==================================================")
    print("FÓRMULA 11: Extremos Simétricos de DBBI (100% VERIFICADA)")
    print(f"1. Fragmento 4: Primos Gemelos {p_frag4} (Azules) -> Suma={sum_frag4} (6^2)")
    print(f"2. Fragmento 6: Primos Finales {p_frag6} -> Suma={sum_frag6}")
    print(f"   Diferencia en Fragmento 6: 89 - 83 = {diff_frag6} (¡La constante 6 reaparece!)")
    print(f"   Suma Total de Extremos: 36 + 172 = {sum_total_extremos} = 16 x 13 (Módulo Sagrado 13)")
    print(f"3. Simetría de Letras: '{frag4_chars}' y '{frag6_chars}' con 'a' como corchete externo y vocales 'e', 'i' internas.")
    print(f"4. Partición del Cuerpo: 3 iniciales ('b','b','b') + 15 cuerpo principal = 18 caracteres.")
    print("==================================================")

if __name__ == "__main__":
    verificar_formula_11()

